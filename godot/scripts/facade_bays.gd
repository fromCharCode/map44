class_name FacadeBays
extends RefCounted
## Vor- und Aufbauten der Fassade mit eigenen Fenstern: Erker, Ecktürme, Zwerchhäuser und Treppenhausbänder.
## Sie liegen im Netz der Gebäudezelle statt im Baukasten: Ihre Fenster kommen dadurch aus demselben Shader wie die übrigen
## der Fassade, ihre Dächer haben die Dachdeckung, und die Straßenansicht bleibt auch in der Ferne gegliedert.

const NOWIN := 0.0

# Prüfskript: ist hier ein Array gesetzt, trägt jeder Eckturm und jedes Zwerchhaus seine Dreiecksbereiche ein
static var probe: Variant = null

# Haubenprofile der Ecktürme: Vector2(Abstand der Dachfläche von der Achse, Höhe), beides in Halbmessern des Schafts
const HELM := [Vector2(1.26, 0.0), Vector2(1.10, 0.10), Vector2(0.97, 0.26), Vector2(0.88, 0.46), Vector2(0.03, 2.95)]
const HAUBE := [Vector2(1.22, 0.0), Vector2(1.25, 0.10), Vector2(1.22, 0.24), Vector2(1.13, 0.42), Vector2(0.98, 0.60), Vector2(0.80, 0.76),
	Vector2(0.63, 0.90), Vector2(0.50, 1.05), Vector2(0.42, 1.22), Vector2(0.39, 1.40), Vector2(0.45, 1.48), Vector2(0.42, 1.64), Vector2(0.30, 1.84),
	Vector2(0.16, 2.06), Vector2(0.07, 2.35), Vector2(0.03, 2.70)]
# Giebelumrisse: halbe Breite und Höhe in Giebelbreiten, von der Traufe zur Spitze
const SCHWEIF := [Vector2(0.5, 0.0), Vector2(0.5, 0.24), Vector2(0.43, 0.264), Vector2(0.379, 0.33), Vector2(0.36, 0.42), Vector2(0.36, 0.50), Vector2(0.30, 0.52),
	Vector2(0.277, 0.627), Vector2(0.212, 0.718), Vector2(0.115, 0.779), Vector2(0.0, 0.80)]
const DREIECK := [Vector2(0.5, 0.0), Vector2(0.5, 0.40), Vector2(0.0, 0.78)]

const SOHLBANK := [Vector2(0.0, -0.13), Vector2(0.06, -0.10), Vector2(0.08, -0.03), Vector2(0.0, 0.0)]
const GURT := [Vector2(0.0, -0.10), Vector2(0.05, -0.08), Vector2(0.05, 0.06), Vector2(0.0, 0.09)]
const KRANZ := [Vector2(0.0, -0.30), Vector2(0.04, -0.30), Vector2(0.06, -0.17), Vector2(0.17, -0.09), Vector2(0.19, 0.0), Vector2(0.0, 0.02)]


class Net:
	## Ziel der Bauteile: Wand, Gliederung und Dach einer Gebäudezelle
	var bld: Buildings
	var walls: Buildings.Surf
	var trim: Buildings.Trim
	var rv: PackedVector3Array
	var rn: PackedVector3Array
	var rc: PackedColorArray
	var ri: PackedInt32Array

	func roof(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, out: Vector3) -> void:
		bld._roof_quad(rv, rn, rc, ri, a, b, c, d, col, out)

	func roof3(a: Vector3, b: Vector3, c: Vector3, col: Color, out: Vector3) -> void:
		bld._roof_tri(rv, rn, rc, ri, a, b, c, col, out)

	func stone(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, out: Vector3) -> void:
		## Gliederungsfläche; die Normale folgt aus den Punkten und zeigt zur Seite out
		var n := (b - a).cross(c - a)
		if n.length_squared() < 1e-10:
			n = (c - a).cross(d - a)
			if n.length_squared() < 1e-10:
				return
		n = n.normalized()
		trim.quad(a, b, c, d, n if n.dot(out) >= 0.0 else -n, col)


static func _v(q: Vector2, y: float) -> Vector3:
	return Vector3(q.x, y, q.y)


static func _axes(w: float) -> int:
	## So viele Achsen dieser Breite teilen sich hinter der Wand einen Raum (gleiche Regel wie im Shader)
	return maxi(int(floorf(5.6 / w)), 2) if w < 1.6 else 2


static func _bits(p: Dictionary, rows: int, plain := true) -> int:
	var b: int = int(p["flags"]) & ~(BuildingFix.F_ASHLAR | BuildingFix.F_RUST | BuildingFix.F_SGRAF | BuildingFix.F_NOWIN)
	var layer := BuildingFix.L_SMOOTH
	if (b & BuildingFix.F_STONE) != 0:
		layer = BuildingFix.L_FINE
	elif not plain:
		layer = int(p["layer"])
	return b + layer * BuildingFix.LAYER + rows * BuildingFix.ROWS


static func _face(net: Net, p: Dictionary, a: Vector2, b: Vector2, y0: float, y1: float, ww: float, axis: int, rid: int, rows: int, col: Color) -> void:
	## Wandfläche von a nach b (außen liegt rechts der Laufrichtung) im Geschossraster des Hauses mit einem Fenster je
	## Geschoss. axis = Platz im gemeinsamen Raum dahinter: Alle Seiten eines Erkers blicken in dasselbe Zimmer.
	var w := a.distance_to(b)
	var e := (b - a) / w
	var gref: float = p["gref"]
	var x0 := w * float(axis)
	var bits := _bits(p, rows)
	if ww <= NOWIN:
		bits |= BuildingFix.F_NOWIN
	net.walls.cur0 = Vector4(16.0 * float(rid), float(int(p["style"]) + 8 * int(p["era"])), p["seed"], w * float(_axes(w)))
	net.walls.cur1 = Vector4(-50.0, 0.0, Buildings.NO_WMIN, -1.0)
	net.walls.cur2 = Vector4(p["fh"], p["y0"], float(bits), Buildings._pack(p["trim"]))
	net.walls.cur3 = Vector4(maxf(ww, 0.1), p["wh"], p["wy"], float(p["shape"]))
	net.walls.quad(_v(a, y0), _v(b, y0), _v(b, y1), _v(a, y1), Vector3(e.y, 0.0, -e.x), col,
		[Vector2(x0, y0 - gref), Vector2(x0 + w, y0 - gref), Vector2(x0 + w, y1 - gref), Vector2(x0, y1 - gref)], Vector2(w, float(p["h"]) + 60.0), Vector3(e.x, 0.0, e.y))


static func _miter(pts: Array, closed: bool, wall: Vector2) -> Array:
	## Versatz je Eckpunkt für ein Profil, das um den Linienzug läuft. Offene Enden bleiben auf der Hauswand (Richtung wall).
	var n := pts.size()
	var nrm: Array = []
	for i in (n if closed else n - 1):
		var e := ((pts[(i + 1) % n] as Vector2) - (pts[i] as Vector2)).normalized()
		nrm.append(Vector2(e.y, -e.x))
	var res: Array = []
	for i in n:
		if not closed and (i == 0 or i == n - 1):
			var q: Vector2 = nrm[0] if i == 0 else nrm[n - 2]
			var w := wall * (-1.0 if i == 0 else 1.0)
			res.append(w / maxf(w.dot(q), 0.3))
		else:
			var q0: Vector2 = nrm[(i + n - 1) % n] if closed else nrm[i - 1]
			var q1: Vector2 = nrm[i]
			res.append((q0 + q1) / (1.0 + q0.dot(q1)))
	return res


static func _belt(net: Net, pts: Array, y: float, prof: Array, col: Color, closed: bool, wall := Vector2.ZERO) -> void:
	## Gesims um einen Linienzug, an den Ecken auf Gehrung
	var m := _miter(pts, closed, wall)
	var n := pts.size()
	for i in (n if closed else n - 1):
		var j := (i + 1) % n
		var e := ((pts[j] as Vector2) - (pts[i] as Vector2)).normalized()
		var out := Vector3(e.y, 0.0, -e.x)
		for k in prof.size() - 1:
			var a: Vector2 = prof[k]
			var b: Vector2 = prof[k + 1]
			var d := (b - a).normalized()
			net.trim.quad(_v((pts[i] as Vector2) + (m[i] as Vector2) * a.x, y + a.y), _v((pts[j] as Vector2) + (m[j] as Vector2) * a.x, y + a.y),
				_v((pts[j] as Vector2) + (m[j] as Vector2) * b.x, y + b.y), _v((pts[i] as Vector2) + (m[i] as Vector2) * b.x, y + b.y),
				out * d.y + Vector3(0.0, -d.x, 0.0), col)


# --- Erker --------------------------------------------------------------------------------------------
static func erker(net: Net, deco: Dictionary, cell_of: Callable, p: Dictionary, s: Dictionary, x: Dictionary, roof_col: Color) -> void:
	## Erker vom ersten Obergeschoss an: Trapezgrundriss oder Kasten, je Geschoss drei Fenster bzw. ein breites
	var e: Vector2 = s["e"]
	var out := Vector2((s["nrm"] as Vector3).x, (s["nrm"] as Vector3).z)
	var o: Vector2 = (s["a"] as Vector2) + e * float(x["along"])
	var trap: bool = x["kind"] == "erker"
	var plan: Array = [Vector2(-1.15, 0.0), Vector2(-0.70, 0.80), Vector2(0.70, 0.80), Vector2(1.15, 0.0)] if trap \
		else [Vector2(-1.10, 0.0), Vector2(-1.10, 0.60), Vector2(1.10, 0.60), Vector2(1.10, 0.0)]
	var pts: Array = []
	for q: Vector2 in plan:
		pts.append(o + e * q.x + out * q.y)
	var f0: float = float(p["gref"]) + float(p["y0"])
	var fh: float = p["fh"]
	var r0: int = x.get("r0", 1)
	var y0 := f0 + float(r0) * fh - 0.25
	var r1: int = x["r1"]
	var y1 := f0 + float(r1 + 1) * fh - 0.15
	var tc: Color = x["trim"]
	var wc: Color = p["trim"] if x["light"] else p["wall"]
	wc.a = 1.0
	var rid: int = x["rid"]
	for i in 3:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		var w := a.distance_to(b)
		var ww := NOWIN
		if trap:
			ww = 0.98 if i == 1 else 0.54
		elif i == 1:
			ww = 1.70
		var ax := _axes(w)
		_face(net, p, a, b, y0, y1, ww, [0, ax / 2 - 1, ax - 1][i], rid, int(p["rows"]), wc)
		if ww > NOWIN:
			FacadeRelief.bay_windows(deco, cell_of, p, a, b, ww, r0, r1, x["tone"])
	for r in range(r0, r1 + 1):
		_belt(net, pts, f0 + float(r) * fh + float(p["wy"]) - 0.02, SOHLBANK, tc, false, e)
	_belt(net, pts, y1, KRANZ, tc, false, e)
	# Konsolfuß: läuft in Stufen zur Wand zurück
	_foot(net, pts, o, [Vector2(1.0, 0.0), Vector2(0.94, -0.10), Vector2(0.94, -0.16), Vector2(0.72, -0.30), Vector2(0.38, -0.46), Vector2(0.06, -0.62)], y0, tc, false)
	if probe != null:
		(probe as Array).append({"art": "erker", "von": 0, "bis": 0, "wand": 0, "wand_bis": 0, "c": o, "y": y0, "net": net})
	# Dach: geneigte Flächen vom Gesims zur Wand, unter dem nächsten Fenster bzw. dem Kranzgesims
	var room := float(p["wy"]) - 0.02 if r1 < int(p["rows"]) - 1 else float(p["gref"]) + float(p["h"]) - float(p["att"]) - y1 - 0.04
	var hc := clampf(room, 0.08, 0.55)
	var rc := roof_col if hc > 0.35 else Color(0.42, 0.44, 0.45, 7.5 / 16.0)
	var m := _miter(pts, false, e)
	var ev: Array = []
	for i in 4:
		ev.append(_v((pts[i] as Vector2) + (m[i] as Vector2) * 0.22, y1 + 0.015))
	var t1 := _v(o - e * 0.62, y1 + hc)
	var t2 := _v(o + e * 0.62, y1 + hc)
	net.roof3(ev[0], ev[1], t1, rc, Vector3.UP)
	net.roof(ev[1], ev[2], t2, t1, rc, Vector3.UP)
	net.roof3(ev[2], ev[3], t2, rc, Vector3.UP)


static func _foot(net: Net, pts: Array, center: Vector2, steps: Array, y0: float, col: Color, closed: bool, home := Vector2.INF) -> void:
	## Auskragender Fuß: der Grundriss schrumpft nach unten auf center zu. home = Punkt, zu dem die Mitte dabei zurückweicht
	var n := pts.size()
	for i in (n if closed else n - 1):
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[(i + 1) % n]
		var e := (b - a).normalized()
		var out := Vector3(e.y, -0.6, -e.x)
		for k in steps.size() - 1:
			var s0: Vector2 = steps[k]
			var s1: Vector2 = steps[k + 1]
			var c0 := center if home == Vector2.INF else home.lerp(center, s0.x)
			var c1 := center if home == Vector2.INF else home.lerp(center, s1.x)
			net.stone(_v(c0 + (a - center) * s0.x, y0 + s0.y), _v(c0 + (b - center) * s0.x, y0 + s0.y),
				_v(c1 + (b - center) * s1.x, y0 + s1.y), _v(c1 + (a - center) * s1.x, y0 + s1.y), col, out)


# --- Ecktürme -----------------------------------------------------------------------------------------
static func turret(net: Net, deco: Dictionary, cell_of: Callable, p: Dictionary, x: Dictionary) -> void:
	## Achteckiger Eckerker mit eigenem Geschoss über der Traufe und Helm oder Welscher Haube
	var c: Vector2 = x["c"]
	var bis: Vector2 = x["bis"]
	var ra: float = x["ra"]                                   # Abstand der Seitenflächen von der Achse
	var f0: float = float(p["gref"]) + float(p["y0"])
	var fh: float = p["fh"]
	var rows: int = p["rows"]
	var y0 := f0 + fh - 0.25
	var y1 := f0 + float(rows) * fh + float(p["wy"]) + float(p["wh"]) + 0.42
	var half := ra * tan(PI / 8.0)
	var tc: Color = x["trim"]
	var wc: Color = p["trim"] if x["light"] else p["wall"]
	wc.a = 1.0
	var ww := clampf(2.0 * half - 0.36, 0.42, float(p["ww"]))
	var pts: Array = []
	for k in 8:
		# Ecken so herum, dass die Außenseite rechts der Laufrichtung liegt; Fläche k zwischen Ecke k und k + 1, Fläche 2 zeigt nach außen
		pts.append(c + bis.rotated((float(k) - 2.5) * PI / 4.0) * (ra / cos(PI / 8.0)))
	var wall_from := net.walls.v.size()
	for k in 8:
		var front: bool = k <= 4
		_face(net, p, pts[k], pts[(k + 1) % 8], y0, y1, ww if front else NOWIN, mini(k, _axes(2.0 * half) - 1), x["rid"], rows + 1, wc)
		if front:
			FacadeRelief.bay_windows(deco, cell_of, p, pts[k], pts[(k + 1) % 8], ww, 1, rows, x["tone"])
	_foot(net, pts, c, [Vector2(1.0, 0.0), Vector2(0.94, -0.12), Vector2(0.94, -0.20), Vector2(0.74, -0.40), Vector2(0.42, -0.68), Vector2(0.10, -0.95)], y0, tc, true, x["home"])
	_belt(net, pts, y0 + 0.06, GURT, tc, true)
	_belt(net, pts, f0 + float(rows) * fh - 0.05, GURT, tc, true)
	_belt(net, pts, y1, KRANZ, tc, true)
	# Haube: je Seite ein Streifen, Ringe von der Traufe zur Spitze. Alle Punkte liegen auf derselben Achse und steigen nur an,
	# benachbarte Streifen teilen sich ihre Kante.
	var roof_from := net.rv.size()
	var prof: Array = HAUBE if x["onion"] else HELM
	var col: Color = x["roof"]
	var ring := func(q: Vector2, k: int) -> Vector3:
		return _v(c + ((pts[k % 8] as Vector2) - c) * q.x, y1 + 0.02 + q.y * ra)
	for k in 8:
		var d := bis.rotated((float(k) - 2.0) * PI / 4.0)
		for i in prof.size() - 1:
			net.roof(ring.call(prof[i], k), ring.call(prof[i], k + 1), ring.call(prof[i + 1], k + 1), ring.call(prof[i + 1], k), col, Vector3(d.x, 0.15, d.y))
	var tip: Vector2 = prof[-1]
	_finial(net, c, y1 + tip.y * ra - 0.02, 0.09 + 0.02 * ra)
	if probe != null:
		(probe as Array).append({"art": "turm", "von": roof_from, "bis": net.rv.size(), "wand": wall_from, "wand_bis": net.walls.v.size(), "c": c, "y": y1, "net": net})


static func _finial(net: Net, c: Vector2, y: float, r: float) -> void:
	## Knauf und Spitze aus Metall
	var col := Color(0.50, 0.42, 0.26, 5.5 / 8.0)
	var prof := [Vector2(0.25, 0.0), Vector2(0.95, 0.55), Vector2(0.95, 1.25), Vector2(0.22, 1.85), Vector2(0.10, 6.0)]
	for k in 6:
		var d0 := Vector2.RIGHT.rotated(TAU * float(k) / 6.0) * r
		var d1 := Vector2.RIGHT.rotated(TAU * float(k + 1) / 6.0) * r
		for i in prof.size() - 1:
			var a: Vector2 = prof[i]
			var b: Vector2 = prof[i + 1]
			net.stone(_v(c + d0 * a.x, y + a.y * r), _v(c + d1 * a.x, y + a.y * r), _v(c + d1 * b.x, y + b.y * r), _v(c + d0 * b.x, y + b.y * r), col, _v(d0 + d1, 0.0))


# --- Zwerchhaus ---------------------------------------------------------------------------------------
static func roof_tris(rf: Array, ref: float) -> Array:
	## Dachdreiecke im Grundriss: [a, b, c, Punkt, Normale nach oben]
	var tris: Array = []
	for t in range(0, rf.size() - 8, 9):
		var a := Vector3(rf[t], ref + float(rf[t + 1]), rf[t + 2])
		var c := Vector3(rf[t + 3], ref + float(rf[t + 4]), rf[t + 5])
		var d := Vector3(rf[t + 6], ref + float(rf[t + 7]), rf[t + 8])
		var n := (c - a).cross(d - a)
		if absf(n.y) < 0.01:
			continue
		tris.append([Vector2(a.x, a.z), Vector2(c.x, c.z), Vector2(d.x, d.z), a, n.normalized() * signf(n.y)])
	return tris


static func roof_at(tris: Array, q: Vector2) -> float:
	## Höhe des Dachs an dieser Stelle, -INF außerhalb
	var y := -INF
	for t: Array in tris:
		if Geometry2D.point_is_inside_triangle(q, t[0], t[1], t[2]):
			var a: Vector3 = t[3]
			var n: Vector3 = t[4]
			y = maxf(y, a.y - (n.x * (q.x - a.x) + n.z * (q.y - a.z)) / n.y)
	return y


static func _reach(tris: Array, q: Vector2, inward: Vector2, y: float) -> float:
	## Wie weit hinter der Wand erreicht das Hauptdach die Höhe y? -1, wenn es darunter bleibt
	var d := 0.2
	while d < 9.0:
		if roof_at(tris, q + inward * d) >= y:
			return d + 0.12
		d += 0.2
	return -1.0


static func _outline(prof: Array, x: float) -> float:
	## Höhe des Giebelumrisses im Abstand x von der Mitte
	for i in range(prof.size() - 1, 0, -1):
		var a: Vector2 = prof[i]
		var b: Vector2 = prof[i - 1]
		if x <= b.x and b.x > a.x:
			return lerpf(a.y, b.y, (x - a.x) / (b.x - a.x))
	return 0.0


static func zwerchhaus(net: Net, deco: Dictionary, cell_of: Callable, p: Dictionary, s: Dictionary, x: Dictionary, tris: Array, y_top: float, roof_col: Color) -> Array:
	## Querhaus über der Traufe: gemauerter Giebel mit Abdeckung und Fenstern, dahinter ein Satteldach, das in das Hauptdach
	## läuft. Gibt [Mitte, Wandrichtung, halbe Breite] zurück (dort keine Gauben) oder nichts, wenn das Dach dafür nicht reicht.
	var e: Vector2 = s["e"]
	var nrm: Vector3 = s["nrm"]
	var inward := -Vector2(nrm.x, nrm.z)
	var o: Vector2 = (s["a"] as Vector2) + e * float(x["along"]) - inward * 0.03
	var prof: Array = SCHWEIF if x["schweif"] else DREIECK
	var eave := Vector2(0.47, 0.20 if x["schweif"] else 0.36)            # Dachlinie hinter dem Giebel, bleibt unter dessen Umriss
	var ridge := 0.66 if x["schweif"] else 0.717
	var w: float = x["w"]
	var de := [0.0, 0.0]
	var dr := -1.0
	for q in 4:
		dr = _reach(tris, o, inward, y_top + ridge * w)
		de[0] = _reach(tris, o - e * eave.x * w, inward, y_top + eave.y * w)
		de[1] = _reach(tris, o + e * eave.x * w, inward, y_top + eave.y * w)
		if dr > 0.0 and de[0] > 0.0 and de[1] > 0.0:
			break
		dr = -1.0
		w *= 0.88
	if dr < 0.0 or w < 2.3:
		if probe != null:
			(probe as Array).append({"art": "abgelehnt"})
		return []
	var tc: Color = x["trim"]
	var wc: Color = p["trim"] if x["light"] else p["wall"]
	wc.a = 1.0
	var base := y_top - 0.02
	var at := func(q: Vector2, back: float) -> Vector3:
		return _v(o + e * q.x * w + inward * back, base + q.y * w)

	# Giebelwand in waagerechten Streifen mit gemeinsamem Fensterraster
	var two: bool = w >= 4.0
	var pitch := 1.46 if two else 2.0
	var ww := 0.92 if two else minf(1.15, w * 0.34)
	var wy := 0.42
	var edge := ((pitch * 0.5 if two else 0.0) + ww * 0.5 + 0.16) / w
	var wh := minf(1.50, _outline(prof, edge) * w - wy - 0.24)
	var bits := _bits(p, 1, false)
	if wh < 0.8:
		bits |= BuildingFix.F_NOWIN
	var nx := 2.0 if two else 1.0
	net.walls.cur0 = Vector4(16.0 * float(int(x["rid"]) + 1), float(int(p["style"]) + 8 * int(p["era"])), p["seed"], pitch * nx)
	net.walls.cur1 = Vector4(-50.0 - (base - float(p["gref"])), 0.0, Buildings.NO_WMIN, -1.0)
	net.walls.cur2 = Vector4(2.75, 0.0, float(bits), Buildings._pack(p["trim"]))
	var code := int(p["shape"])
	net.walls.cur3 = Vector4(ww, maxf(wh, 0.8), wy, float((code & ~255) + (code & 3) * 85))
	var xm := pitch * nx * 0.5
	var from := net.walls.v.size()
	for i in prof.size() - 1:
		var a: Vector2 = prof[i]
		var b: Vector2 = prof[i + 1]
		if b.y - a.y < 0.001:
			continue
		var uv: Array = [Vector2(xm - a.x * w, a.y * w), Vector2(xm + a.x * w, a.y * w), Vector2(xm + b.x * w, b.y * w), Vector2(xm - b.x * w, b.y * w)]
		if b.x < 0.001:
			net.walls.tri(at.call(Vector2(-a.x, a.y), 0.0), at.call(a, 0.0), at.call(b, 0.0), nrm, wc, [uv[0], uv[1], uv[2]], Vector2(pitch, 60.0), Vector3(e.x, 0.0, e.y))
		else:
			net.walls.quad(at.call(Vector2(-a.x, a.y), 0.0), at.call(a, 0.0), at.call(b, 0.0), at.call(Vector2(-b.x, b.y), 0.0), nrm, wc, uv, Vector2(pitch, 60.0), Vector3(e.x, 0.0, e.y))
	if wh >= 0.8:
		for k in int(nx):
			FacadeRelief.gable_window(deco, cell_of, p, o, e, (float(k) + 0.5) * pitch - xm, base + wy, ww, wh, x["tone"], base + 0.58 * w if x["schweif"] and k == 0 else 0.0)

	# Abdeckung entlang des Umrisses: vorn 9 cm vor der Wand, hinten bis zur Rückseite der 34 cm starken Giebelmauer
	const TH := 0.09
	const BACK := 0.34
	for sg: float in [-1.0, 1.0]:
		var pts: Array = []
		for q: Vector2 in prof:
			pts.append(Vector2(q.x * sg, q.y))
		var off: Array = []
		for i in pts.size():
			var m := Vector2.ZERO
			for k: int in [i - 1, i]:
				if k >= 0 and k < pts.size() - 1:
					var t := ((pts[k + 1] as Vector2) - (pts[k] as Vector2)).normalized()
					m += Vector2(t.y, -t.x) * sg
			if i == pts.size() - 1:
				m = Vector2(0.0, 1.0)                              # Spitze: beide Hälften treffen sich senkrecht über der Mitte
			m = m.normalized()
			off.append(m * TH / w / (1.0 if i == 0 or i == pts.size() - 1 else maxf(m.dot(_seg_normal(pts, i, sg)), 0.6)))
		for i in pts.size() - 1:
			var a: Vector2 = pts[i]
			var b: Vector2 = pts[i + 1]
			var a1 := a + (off[i] as Vector2)
			var b1 := b + (off[i + 1] as Vector2)
			var n2 := _seg_normal(pts, i + 1, sg)
			var n3 := Vector3(e.x * n2.x, n2.y, e.y * n2.x)
			net.stone(at.call(a1, -TH), at.call(b1, -TH), at.call(b1, BACK), at.call(a1, BACK), tc, n3)              # oben
			net.stone(at.call(a, -TH), at.call(b, -TH), at.call(b1, -TH), at.call(a1, -TH), tc, nrm)                   # Stirn
			net.stone(at.call(a, 0.0), at.call(b, 0.0), at.call(b, -TH), at.call(a, -TH), tc, -n3)                      # Unterseite
			# Rückseite der Giebelmauer über dem Dach
			net.stone(at.call(a1, BACK), at.call(b1, BACK), at.call(Vector2(0.0, b1.y), BACK), at.call(Vector2(0.0, a1.y), BACK), tc, -nrm)
	# Satteldach und Seitenwände
	var roof_from := net.rv.size()
	var rf: Vector3 = at.call(Vector2(0.0, ridge), BACK - 0.06)
	var rb: Vector3 = at.call(Vector2(0.0, ridge), dr)
	for k in 2:
		var sg := -1.0 if k == 0 else 1.0
		var side := Vector3(e.x, 0.0, e.y) * sg
		var ef: Vector3 = at.call(Vector2(eave.x * sg, eave.y), BACK - 0.06)
		var eb: Vector3 = at.call(Vector2(eave.x * sg, eave.y), de[k])
		var lap := (ef - rf).normalized() * 0.14                       # Dachüberstand über die Seitenwand
		net.roof(ef + lap, rf, rb, eb + lap, roof_col, Vector3.UP + side)
		var foot := Vector3(ef.x, base - 0.25, ef.z)
		var cheek := wc
		cheek.a = 1.5 / 8.0
		net.trim.tri(foot, ef, eb, side, cheek)
	if probe != null:
		(probe as Array).append({"art": "zwerch", "von": roof_from, "bis": net.rv.size(), "wand": from, "wand_bis": net.walls.v.size(), "c": o, "y": base, "n": nrm, "net": net})
	return [o, e, w * 0.5]


static func _seg_normal(pts: Array, i: int, sg: float) -> Vector2:
	var k := maxi(i - 1, 0)
	var t := ((pts[k + 1] as Vector2) - (pts[k] as Vector2)).normalized()
	return Vector2(t.y, -t.x) * sg
