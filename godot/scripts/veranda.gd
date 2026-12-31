class_name Veranda
extends Node3D
## Holzveranden an Villen und Mietvillen in Blasewitz, Loschwitz, auf dem Weißen Hirsch und in den Nachbarvierteln.
##
## Welche Häuser, wie viele Geschosse und welche Farbe steht in assets/stadtteile/veranden.json (tools/stadtteile/veranden.py). Aufruf aus
## StadtteilBauten.einbauen, also vor den Gebäuden: Der glatte Anbau der Karte entfällt, hier entsteht an gleicher Stelle ein Ständerwerk mit Brüstungen,
## Bogenstreben, Sprossenfenstern und Dach oder Austritt. Je Veranda zwei Stufen und eine Kollisionshülle.

const PFAD := "res://assets/stadtteile/veranden.json"
const NAH := 80.0
const WEIT := 1400.0
const FELD := 1.1                 # angestrebte Breite eines Fensterfelds
enum {GLAS, OFFEN, OBEN, UNTEN}   # verglast, offen, nur oben offen, nur unten offen

static var enabled := not OS.has_environment("MAP44_OHNE_VERANDA")
static var _liste := {}
static var _holz: StandardMaterial3D
static var _deckungen := {}        # Dachdeckung je gemessener Dachfarbe
static var _schloss := Mutex.new()

var _v := [PackedVector3Array(), PackedVector3Array(), PackedVector3Array()]      # Ecken je Werkstoff: 0 Holz, Stein und Blech, 1 Glas, 2 Dachdeckung
var _n := [PackedVector3Array(), PackedVector3Array(), PackedVector3Array()]
var _c := [PackedColorArray(), PackedColorArray(), PackedColorArray()]
var _t := [PackedVector2Array(), PackedVector2Array(), PackedVector2Array()]      # Lage in Metern, für Glas und Deckung
var _o: Vector3                    # Ursprung der laufenden Wand auf Höhe 0
var _u: Vector3                    # entlang der Wand
var _w: Vector3                    # nach außen


static func einbauen(tile: Tile) -> void:
	var aus := tausche(tile.city["buildings"], tile.key)
	if aus[1] != null:
		tile.city["buildings"] = aus[0]
		tile._mods.append(aus[1])


static func tausche(blds: Array, kachel: String) -> Array:
	## Rückgabe: [Gebäude ohne die ersetzten Anbauten, Knoten mit den Veranden oder null]
	_laden()
	var hier: Dictionary = _liste.get(kachel, {})
	if not enabled or hier.is_empty():
		return [blds, null]
	var g := Veranda.new()
	g.name = "Veranden"
	var bleibt := []
	for b: Dictionary in blds:
		if hier.has(b["id"]):
			g._setze(b, hier[b["id"]])
		else:
			bleibt.append(b)
	return [bleibt, g]


static func _laden() -> void:
	_schloss.lock()
	if _liste.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(PFAD)) if FileAccess.file_exists(PFAD) else null
		_liste = d["kachel"] if d is Dictionary else {"": {}}
		_holz = StandardMaterial3D.new()
		_holz.vertex_color_use_as_albedo = true
		_holz.cull_mode = BaseMaterial3D.CULL_DISABLED
		_holz.roughness = 0.72
	_schloss.unlock()


func _setze(b: Dictionary, e: Array) -> void:
	var ring := PackedVector2Array()
	for q: Array in b["rings"][0]:
		ring.append(Vector2(q[0], q[1]))
	var mitte := Vector2.ZERO
	for q in ring:
		mitte += q / ring.size()
	for i in ring.size():
		ring[i] -= mitte
	var los := absi(hash(b["id"]))
	var faces := PackedVector3Array()
	for nah: bool in [true, false]:
		var top := _bauen(b, e, ring, mitte, nah, los, faces)
		var netz := ArrayMesh.new()
		for s in 3:
			if _v[s].is_empty():
				continue
			var a := []
			a.resize(Mesh.ARRAY_MAX)
			a[Mesh.ARRAY_VERTEX] = _v[s]
			a[Mesh.ARRAY_NORMAL] = _n[s]
			a[Mesh.ARRAY_COLOR] = _c[s]
			if s > 0:
				a[Mesh.ARRAY_TEX_UV] = _t[s]
			netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
			Ladetakt.netz(a)
			netz.surface_set_material(netz.get_surface_count() - 1, [_holz, StadtteilBauten._mats.get("GlasHaus"), _deckung(b["roof_col"]) if s == 2 else null][s])
			_v[s] = PackedVector3Array()
			_n[s] = PackedVector3Array()
			_c[s] = PackedColorArray()
			_t[s] = PackedVector2Array()
		var mi := MeshInstance3D.new()
		mi.mesh = netz
		mi.position = Vector3(mitte.x, 0.0, mitte.y)
		mi.custom_aabb = AABB(Vector3(-7, float(b["base"]) - 0.5, -7), Vector3(14, top - float(b["base"]) + 2.0, 14))
		mi.visibility_range_begin = 0.0 if nah else NAH
		mi.visibility_range_end = NAH if nah else WEIT
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		add_child(mi)
	var body := StaticBody3D.new()
	body.position = Vector3(mitte.x, 0.0, mitte.y)
	body.collision_layer = 1
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(faces)
	var cs := CollisionShape3D.new()
	cs.shape = sh
	body.add_child(cs)
	add_child(body)


## Baut eine Stufe in _v, _n, _c. Rückgabe: Oberkante der Wände
func _bauen(b: Dictionary, e: Array, ring: PackedVector2Array, mitte: Vector2, nah: bool, los: int, faces: PackedVector3Array) -> float:
	var gesch := int(e[0])
	var holz := Color.html(e[1])
	var fuell := Color.html(e[2])
	var art := int(e[3])
	var austritt := int(e[6]) == 1
	var stein := Color.html(e[7])
	var frei := int(e[8])
	var ref := float(b["ref"])
	var unten := float(b["base"]) - 0.5
	var y0 := ref + float(e[4])
	var top := ref + (float(e[5]) if float(e[5]) > 0.0 else float(b["eave"]))
	var hs := (top - y0) / gesch
	var dreh := 1.0 if Geometry2D.is_polygon_clockwise(ring) else -1.0
	var m := ring.size()
	var kragen := ring.duplicate()                     # Grundriss mit Dachüberstand an den freien Seiten
	var hinten := -1
	for i in m:
		var a := ring[i]
		var z := ring[(i + 1) % m]
		if (frei >> i) & 1 == 0:
			if hinten < 0 or a.distance_to(z) > ring[hinten].distance_to(ring[(hinten + 1) % m]):
				hinten = i
			continue
		var d := (z - a).normalized()
		var r := Vector2(d.y, -d.x) * -dreh * 0.28
		kragen[i] += r
		kragen[(i + 1) % m] += r
	for i in m:
		var a := ring[i]
		var z := ring[(i + 1) % m]
		var l := a.distance_to(z)
		if (frei >> i) & 1 == 0 or l < 0.1:
			continue
		_wand_an(a, z, dreh)
		if nah:
			var p := _p(0, unten, 0)
			var q := _p(l, unten, 0)
			var h := Vector3(0, top - unten, 0)
			faces.append_array(PackedVector3Array([p, q, q + h, p, q + h, p + h]))
		_unterbau(l, unten, y0, stein, holz, nah, los + i)
		var nf := maxi(1, roundi(l / FELD))
		for k in gesch:
			var offen := art == OFFEN or (art == OBEN and k == gesch - 1) or (art == UNTEN and k == 0)
			_geschoss(l, nf, y0 + hs * k, hs, holz, fuell, offen, nah, los + k * 3)
		if nah:
			for k in nf + 1:
				_kasten(l * k / nf, (y0 + top) * 0.5, -0.05, 0.16 if k == 0 or k == nf else 0.12, top - y0, 0.17, holz)
		if austritt:
			_gelaender(l, nf, top + 0.12, holz, fuell, nah)
	if hinten >= 0:
		_rueckwand(ring[hinten], ring[(hinten + 1) % m], dreh, y0, hs, gesch, art, nah)
	for k in range(0 if nah else gesch, gesch + 1):    # Böden und Decken
		_flaeche(ring, y0 + hs * k - 0.02, holz.lerp(Color.html("#9a8f80"), 0.45))
	_dach(b, e, ring, kragen, mitte, frei, hinten, top, austritt, holz, nah)
	return top


func _wand_an(a: Vector2, z: Vector2, dreh: float) -> void:
	var d := (z - a).normalized()
	_o = Vector3(a.x, 0.0, a.y)
	_u = Vector3(d.x, 0.0, d.y)
	_w = Vector3(d.y, 0.0, -d.x) * -dreh


func _unterbau(l: float, unten: float, y0: float, stein: Color, holz: Color, nah: bool, los: int) -> void:
	_tafel(0.0, l, unten, y0, 0.02, stein)
	if nah:
		_kasten(l * 0.5, y0 - 0.06, 0.03, l + 0.12, 0.12, 0.14, stein.lightened(0.12))
	if y0 - unten < 3.2:
		return
	var n := maxi(1, roundi(l / 1.7))                  # gemauertes Untergeschoss mit Fenstern
	for k in n:
		var x := l * (k + 0.5) / n
		var yb := y0 - 2.35
		_scheibe(x - 0.45, x + 0.45, yb, yb + 1.5, 0.03, los + k)
		if nah:
			for r: Array in [[x - 0.48, yb + 0.75, 0.08, 1.6], [x + 0.48, yb + 0.75, 0.08, 1.6], [x, yb + 0.75, 0.05, 1.5], [x, yb + 1.53, 1.04, 0.08], [x, yb + 1.05, 0.9, 0.05]]:
				_kasten(r[0], r[1], 0.04, r[2], r[3], 0.06, holz)
			_kasten(x, yb - 0.07, 0.06, 1.2, 0.10, 0.16, stein.lightened(0.12))


func _geschoss(l: float, nf: int, y: float, hs: float, holz: Color, fuell: Color, offen: bool, nah: bool, los: int) -> void:
	var br := y + 0.95                                  # Oberkante der Brüstung
	var kopf := y + hs - minf(0.42, hs * 0.14)          # Unterkante des Frieses
	_tafel(0.0, l, y, br, -0.02, fuell)
	_tafel(0.0, l, kopf, y + hs, -0.02, fuell)
	if not nah:
		if offen:
			_tafel(0.0, l, br, kopf, -0.25, holz.darkened(0.7))
		else:
			_scheibe(0.0, l, br, kopf, -0.06, los, l * 0.5, l * 0.5)
		for k in nf + 1:
			_tafel(maxf(l * k / nf - 0.07, 0.0), minf(l * k / nf + 0.07, l), y, y + hs, 0.02, holz)
		return
	_kasten(l * 0.5, y + 0.08, 0.02, l + 0.1, 0.17, 0.14, holz)
	_kasten(l * 0.5, br + 0.03, 0.03, l + 0.1, 0.08, 0.17, holz)
	_kasten(l * 0.5, kopf + 0.03, 0.01, l + 0.06, 0.07, 0.12, holz)
	var hell := fuell.lightened(0.10)
	var rahmen := fuell if fuell.v > 0.8 else holz     # helle Fensterrahmen im dunklen Ständerwerk
	for k in nf:
		var x0 := l * k / nf + 0.07
		var x1 := l * (k + 1) / nf - 0.07
		var xm := (x0 + x1) * 0.5
		_kasten(xm, y + 0.55, -0.005, x1 - x0 - 0.16, 0.56, 0.04, hell)
		_kasten(xm, (kopf + y + hs) * 0.5 + 0.02, -0.005, x1 - x0 - 0.12, (y + hs - kopf) - 0.16, 0.04, hell)
		var rb := minf((x1 - x0) * 0.5, 0.48)
		_bogen(x0, x1, kopf, rb, holz)
		if offen:
			continue
		_scheibe(x0, x1, br, kopf, -0.08, los, l * 0.5, l * 0.5)
		var kf := lerpf(br, kopf, 0.66)
		_kasten(xm, kf, -0.06, x1 - x0, 0.06, 0.05, rahmen)
		_kasten(xm, (br + kopf) * 0.5, -0.06, 0.05, kopf - br, 0.05, rahmen)
		for s: float in [-0.25, 0.25]:
			_kasten(xm + s * (x1 - x0), (kf + kopf) * 0.5, -0.065, 0.028, kopf - kf, 0.03, rahmen)


## Zwickelbretter unter dem Fries: Viertelkreise an beiden Pfosten
func _bogen(x0: float, x1: float, yk: float, r: float, farbe: Color) -> void:
	for s: Array in [[x0, 1.0], [x1, -1.0]]:
		var ecke := _p(s[0], yk, -0.03)
		for i in 4:
			var a := PI * 0.5 * i / 4.0
			var z := PI * 0.5 * (i + 1) / 4.0
			var p := _p(s[0] + s[1] * r * (1.0 - cos(a)), yk - r * (1.0 - sin(a)), -0.03)
			var q := _p(s[0] + s[1] * r * (1.0 - cos(z)), yk - r * (1.0 - sin(z)), -0.03)
			_dreieck(0, ecke, p, q, _w, farbe)


func _gelaender(l: float, nf: int, y: float, holz: Color, fuell: Color, nah: bool) -> void:
	_tafel(0.0, l, y + 0.08, y + 0.80, 0.0, fuell)
	if not nah:
		return
	_kasten(l * 0.5, y + 0.88, 0.0, l + 0.14, 0.08, 0.14, holz)
	_kasten(l * 0.5, y + 0.06, 0.0, l + 0.1, 0.08, 0.10, holz)
	for k in nf + 1:
		_kasten(l * k / nf, y + 0.48, 0.0, 0.12, 0.96, 0.12, holz)
	for k in nf:
		_kasten(l * (k + 0.5) / nf, y + 0.45, 0.01, l / nf - 0.3, 0.48, 0.05, fuell.lightened(0.10))


## Glastür zum Haus hinter offenen Geschossen
func _rueckwand(a: Vector2, z: Vector2, dreh: float, y0: float, hs: float, gesch: int, art: int, nah: bool) -> void:
	if art == GLAS or not nah:
		return
	_wand_an(a, z, dreh)
	var x := a.distance_to(z) * 0.5
	for k in gesch:
		if art == OFFEN or (art == OBEN and k == gesch - 1) or (art == UNTEN and k == 0):
			var y := y0 + hs * k
			_scheibe(x - 0.6, x + 0.6, y + 0.1, y + 2.35, -0.30, k)
			for r: Array in [[x - 0.63, 1.2, 0.08, 2.4], [x + 0.63, 1.2, 0.08, 2.4], [x, 1.2, 0.07, 2.4], [x, 2.38, 1.34, 0.08], [x, 1.75, 1.2, 0.05]]:
				_kasten(r[0], y + r[1], -0.31, r[2], r[3], 0.06, Color.html("#cfcbc0"))


func _dach(b: Dictionary, e: Array, ring: PackedVector2Array, kragen: PackedVector2Array, mitte: Vector2, frei: int, hinten: int, top: float, austritt: bool, holz: Color, nah: bool) -> void:
	var m := ring.size()
	var blech := Color.html(b["roof_col"]).lerp(Color.html("#4a4d50"), 0.5)
	var karte: Array = b["roof"] if b["roof"] is Array else []
	var hoch := 0.0
	for i in range(1, karte.size(), 3):
		hoch = maxf(hoch, float(karte[i]) - float(b["eave"]))
	var hoehe := PackedFloat32Array()                   # Dachhöhe an den Ecken des Überstands
	var tief := PackedFloat32Array()
	for q in kragen:
		tief.append(Geometry2D.get_closest_point_to_segment_uncapped(q, ring[hinten], ring[(hinten + 1) % m]).distance_to(q) if hinten >= 0 else 0.0)
	var vorn := 0.0
	for g in tief:
		vorn = maxf(vorn, g)
	for g in tief:                                      # Pultdach: vorn an der Wandkrone, zum Haus hin ansteigend
		hoehe.append(top + (0.10 if austritt or hinten < 0 else 0.03 + (vorn - g) * 0.16))
	for i in m:                                         # Traufbrett
		if (frei >> i) & 1 == 0:
			continue
		var j := (i + 1) % m
		var p := Vector3(kragen[i].x, hoehe[i], kragen[i].y)
		var q := Vector3(kragen[j].x, hoehe[j], kragen[j].y)
		var t := Vector3(0, 0.16, 0)
		var n := (q - p).cross(Vector3.UP).normalized()
		_dreieck(0, p, q, q - t, n, holz)
		_dreieck(0, p, q - t, p - t, n, holz)
		if nah and not austritt and absf(p.y - q.y) < 0.02:
			var a := q - p
			var aus := Vector3(a.z, 0.0, -a.x).normalized()
			_rinne(p, q, aus if aus.dot((p + q) * 0.5) > 0.0 else -aus)
	var idx := Geometry2D.triangulate_polygon(kragen)
	for i in range(0, idx.size(), 3):
		var d := []
		for k in 3:
			d.append(Vector3(kragen[idx[i + k]].x, hoehe[idx[i + k]], kragen[idx[i + k]].y))
		_dreieck(0, d[0], d[1], d[2], Vector3.UP, blech)
	if hoch < 0.4 or float(e[5]) > 0.0 or austritt:
		return
	var dreiecke := []                                  # steiles Dach der Karte, etwa ein Giebel über der Veranda
	for i in range(0, karte.size() - 8, 9):
		var d := []
		for k in 3:
			d.append(Vector3(float(karte[i + k * 3]) - mitte.x, float(b["ref"]) + float(karte[i + k * 3 + 1]) + 0.1, float(karte[i + k * 3 + 2]) - mitte.y))
		var n: Vector3 = ((d[1] - d[0]) as Vector3).cross(d[2] - d[0])
		if n.length() < 0.002:
			continue
		n = n.normalized() * (1.0 if n.y >= 0.0 else -1.0)
		if n.y > 0.2:
			dreiecke.append([d, n])
		else:
			_dreieck(0, d[0], d[1], d[2], n, holz)
		for k in 3:                                     # Giebelfeld zwischen Wandkrone und Dachrand
			var p: Vector3 = d[k]
			var q: Vector3 = d[(k + 1) % 3]
			if maxf(p.y, q.y) < top + 0.25:
				continue
			for r in m:
				var r0 := ring[r]
				var r1 := ring[(r + 1) % m]
				if (frei >> r) & 1 == 1 and _nahe(p, r0, r1) and _nahe(q, r0, r1):
					var w := (q - p).cross(Vector3.UP).normalized()
					_viereck(0, p, q, Vector3(q.x, top, q.z), Vector3(p.x, top, p.z), w if w.dot(p) > 0.0 else -w, Color.html(e[2] if int(e[6]) == 2 else b["wall"]))
	_deckflaechen(dreiecke, ring, frei, holz, Color.html(b["roof_col"]), top, nah)


## Dachflächen mit Deckung. Benachbarte Dreiecke gleicher Neigung bilden ein Feld, dessen freie Ränder als Traufe oder Ortgang überstehen
func _deckflaechen(dreiecke: Array, ring: PackedVector2Array, frei: int, holz: Color, farbe: Color, top: float, nah: bool) -> void:
	var feld := range(dreiecke.size())
	var kanten := {}                                    # Kante -> Dreiecke
	for i in dreiecke.size():
		for k in 3:
			var s := _kante(dreiecke[i][0][k], dreiecke[i][0][(k + 1) % 3])
			kanten[s] = kanten.get(s, []) + [i]
	for lauf in dreiecke.size():
		for s: String in kanten:
			var h: Array = kanten[s]
			if h.size() == 2 and (dreiecke[h[0]][1] as Vector3).dot(dreiecke[h[1]][1]) > 0.998:
				var kl: int = mini(feld[h[0]], feld[h[1]])
				feld[h[0]] = kl
				feld[h[1]] = kl
	var raender := []                                   # je Kante eines Felds [Dreieck, p, q, nach außen, Überstand, Art]
	var am_punkt := {}
	for i in dreiecke.size():
		var d: Array = dreiecke[i][0]
		var n: Vector3 = dreiecke[i][1]
		for k in 3:
			var p: Vector3 = d[k]
			var q: Vector3 = d[(k + 1) % 3]
			var h: Array = kanten[_kante(p, q)]
			if p.distance_to(q) < 0.02 or (h.size() == 2 and feld[h[0]] == feld[h[1]]):
				continue
			var aussen := (q - p).cross(n).normalized()
			if aussen.dot((d[(k + 2) % 3] as Vector3) - p) > 0.0:
				aussen = -aussen
			var art := ""
			if h.size() == 1 and _frei_am_rand((p + q) * 0.5, ring, frei):
				art = "ortgang" if absf(p.y - q.y) > 0.12 * p.distance_to(q) or absf(aussen.y) < 0.12 else ("traufe" if aussen.y < 0.0 and p.y > top + 0.2 else "")
			var e := [i, p, q, aussen, {"ortgang": 0.17, "traufe": 0.24, "": 0.0}[art], art, h]
			raender.append(e)
			for x: Vector3 in [p, q]:
				var s := str(feld[i]) + _punkt(x)
				am_punkt[s] = am_punkt.get(s, []) + [e]
	var weg := {}                                       # Verschiebung der Eckpunkte in der Dachebene
	for s: String in am_punkt:
		var l: Array = am_punkt[s]
		var a: Array = l[0]
		var z: Array = l[-1]
		var na: Vector3 = a[3]
		var nz: Vector3 = z[3]
		var c := na.dot(nz)
		var o := na * float(a[4]) if float(a[4]) >= float(z[4]) else nz * float(z[4])
		if absf(c) < 0.95:
			o = (na * (float(a[4]) - c * float(z[4])) + nz * (float(z[4]) - c * float(a[4]))) / (1.0 - c * c)
		weg[s] = o.limit_length(0.6)
	for i in dreiecke.size():
		var n: Vector3 = dreiecke[i][1]
		var quer := Vector3.UP.cross(n).normalized()
		var hang := n.cross(quer)
		var p := []
		var uv := []
		for x: Vector3 in dreiecke[i][0]:
			var y: Vector3 = x + weg.get(str(feld[i]) + _punkt(x), Vector3.ZERO)
			p.append(y)
			uv.append(Vector2(y.dot(quer), y.dot(hang)))
		_dreieck(2, p[0], p[1], p[2], n, Color(1.0, 1.0, 0.45, 1.0), uv)
	var zink := Color.html("#6a6e70")
	var first := farbe.darkened(0.12)
	for e: Array in raender:
		var i: int = e[0]
		var n: Vector3 = dreiecke[i][1]
		var p: Vector3 = e[1] + weg[str(feld[i]) + _punkt(e[1])]
		var q: Vector3 = e[2] + weg[str(feld[i]) + _punkt(e[2])]
		var flach := Vector3(e[3].x, 0.0, e[3].z).normalized()
		if e[5] == "":                                  # First und Grat: Kappe über beiden Feldern
			var h: Array = e[6]
			if nah and h.size() == 2:
				var o: int = h[1] if h[0] == i else h[0]
				if (dreiecke[o][1] as Vector3).dot(e[3]) > 0.05:
					var hoch := (n + (dreiecke[o][1] as Vector3)).normalized() * 0.05
					_viereck(0, p + hoch, q + hoch, q - e[3] * 0.10 + n * 0.03, p - e[3] * 0.10 + n * 0.03, n, first)
			continue
		var tief := Vector3(0, 0.20 if e[5] == "ortgang" else 0.15, 0)
		if e[5] == "ortgang":
			_viereck(0, p + n * 0.02, q + n * 0.02, q - tief, p - tief, flach, holz)
			if nah:                                     # Windbrett mit Blechabdeckung
				_viereck(0, p - flach * 0.04, q - flach * 0.04, q - flach * 0.04 - tief, p - flach * 0.04 - tief, -flach, holz)
				_viereck(0, p - tief, q - tief, q - flach * 0.04 - tief, p - flach * 0.04 - tief, Vector3.DOWN, holz)
				_viereck(0, p + n * 0.03 + flach * 0.02, q + n * 0.03 + flach * 0.02, q + n * 0.03 - e[3] * 0.09, p + n * 0.03 - e[3] * 0.09, n, zink)
		else:
			_viereck(0, p, q, q - tief, p - tief, flach, holz)
			if nah:                                     # Halbrunde Rinne und Sparrenköpfe
				_rinne(p, q, flach)
				var l := p.distance_to(q)
				var laengs := (q - p) / maxf(l, 0.01)
				for k in roundi(l / 0.75):
					var c := p + laengs * (l * (k + 0.5) / roundi(l / 0.75)) - n * 0.03
					var r := c - (e[3] as Vector3) * 0.30
					var b := laengs * 0.045
					var u := Vector3(0, 0.12, 0)
					_viereck(0, c - b - u, c + b - u, r + b - u, r - b - u, Vector3.DOWN, holz)
					for s: float in [-1.0, 1.0]:
						_viereck(0, c + b * s, r + b * s, r + b * s - u, c + b * s - u, laengs * s, holz)
		if nah:                                         # Untersicht des Überstands
			var u := Vector3(0, 0.05, 0)
			_viereck(0, p - u, q - u, e[2] - u, e[1] - u, Vector3.DOWN, holz.lightened(0.08))


## Halbrunde Hängerinne vor einer Traufkante
func _rinne(p: Vector3, q: Vector3, flach: Vector3) -> void:
	var vor := p
	var ende := q
	for k in 5:
		var w := PI * k / 4.0
		var o := flach * 0.065 * (1.0 - cos(w)) - Vector3(0, 0.02 + 0.065 * sin(w), 0)
		if k > 0:
			_viereck(0, vor, ende, q + o, p + o, (flach * -cos(w - PI / 8.0) - Vector3.UP * sin(w - PI / 8.0)).normalized(), Color.html("#6a6e70"))
		vor = p + o
		ende = q + o


## Deckung im gemessenen Farbton des Hauses: rötliche Dächer als Biberschwanz, graue als Schiefer
static func _deckung(farbe: String) -> Material:
	_schloss.lock()
	if not _deckungen.has(farbe):
		var c := Color.html(farbe)
		var m := RenderUtil.kopie(StadtteilBauten._mats["Biberschwanz" if c.r - c.b > 0.075 else "Schieferschuppen"])
		var l := c.srgb_to_linear()
		var v := Vector3(l.r, l.g, l.b)
		m.set_shader_parameter("c_hell", v * 1.35)
		m.set_shader_parameter("c_mittel", v * 0.95)
		m.set_shader_parameter("c_dunkel", v * 0.45)
		_deckungen[farbe] = m
	var aus: Material = _deckungen[farbe]
	_schloss.unlock()
	return aus


static func _punkt(p: Vector3) -> String:
	return "%d,%d,%d;" % [roundi(p.x * 25.0), roundi(p.y * 25.0), roundi(p.z * 25.0)]


static func _kante(p: Vector3, q: Vector3) -> String:
	var a := _punkt(p)
	var z := _punkt(q)
	return a + z if a < z else z + a


## Liegt der Punkt am Rand über einer freien Seite des Anbaus?
static func _frei_am_rand(p: Vector3, ring: PackedVector2Array, frei: int) -> bool:
	var beste := INF
	var f := false
	for i in ring.size():
		var x := Vector2(p.x, p.z)
		var l := x.distance_to(Geometry2D.get_closest_point_to_segment(x, ring[i], ring[(i + 1) % ring.size()]))
		if l < beste - 0.01:
			beste = l
			f = (frei >> i) & 1 == 1
	return f and beste < 0.4


static func _nahe(p: Vector3, a: Vector2, b: Vector2) -> bool:
	var q := Vector2(p.x, p.z)
	return q.distance_to(Geometry2D.get_closest_point_to_segment(q, a, b)) < 0.15


# ---- Grundformen in Wandkoordinaten: x entlang, y Höhe, t nach außen ----

func _p(x: float, y: float, t: float) -> Vector3:
	return _o + _u * x + _w * t + Vector3(0, y, 0)


func _dreieck(s: int, a: Vector3, b: Vector3, c: Vector3, n: Vector3, farbe: Color, uv := []) -> void:
	## Vorderseite nach n: Godot zeichnet im Uhrzeigersinn
	var gut := (b - a).cross(c - a).dot(n) <= 0.0
	_v[s].append_array(PackedVector3Array([a, b, c] if gut else [a, c, b]))
	_n[s].append_array(PackedVector3Array([n, n, n]))
	var f := farbe.srgb_to_linear() if s == 0 else farbe
	_c[s].append_array(PackedColorArray([f, f, f]))
	if s > 0:
		_t[s].append_array(PackedVector2Array([uv[0], uv[1], uv[2]] if gut else [uv[0], uv[2], uv[1]]))


func _viereck(s: int, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, farbe: Color) -> void:
	_dreieck(s, a, b, c, n, farbe)
	_dreieck(s, a, c, d, n, farbe)


func _tafel(x0: float, x1: float, y0: float, y1: float, t: float, farbe: Color) -> void:
	_viereck(0, _p(x0, y0, t), _p(x1, y0, t), _p(x1, y1, t), _p(x0, y1, t), _w, farbe)


## Scheibe mit Raum dahinter (shaders/haus_glas.gdshader). rm, hb: Mitte und halbe Breite der Fensterreihe, hinter der ein gemeinsamer Raum liegt
func _scheibe(x0: float, x1: float, y0: float, y1: float, t: float, los: int, rm := INF, hb := 0.0) -> void:
	if rm == INF:
		rm = (x0 + x1) * 0.5
		hb = (x1 - x0) * 0.5
	# Die Lage zählt im Shader nach rechts, von außen gesehen
	var s := 1.0 if _u.dot(Vector3.UP.cross(_w)) > 0.0 else -1.0
	var ecken := [Vector2(x0, y0), Vector2(x1, y0), Vector2(x1, y1), Vector2(x0, y1)]
	var f := Color(1.0, 0.0, float(los * 37 % 101) / 101.0, minf((hb + 1.0) / 8.0, 1.0))
	for d: Array in [[0, 1, 2], [0, 2, 3]]:
		var p := []
		var uv := []
		for k: int in d:
			p.append(_p(ecken[k].x, ecken[k].y, t))
			uv.append(Vector2((ecken[k].x - rm) * s, ecken[k].y - y1))
		_dreieck(1, p[0], p[1], p[2], _w, f, uv)


func _kasten(x: float, y: float, t: float, bx: float, by: float, bt: float, farbe: Color) -> void:
	## Quader ohne Rückseite
	var hx := bx * 0.5
	var hy := by * 0.5
	var t0 := t - bt * 0.5
	var t1 := t + bt * 0.5
	_viereck(0, _p(x - hx, y - hy, t1), _p(x + hx, y - hy, t1), _p(x + hx, y + hy, t1), _p(x - hx, y + hy, t1), _w, farbe)
	for s: float in [-1.0, 1.0]:
		_viereck(0, _p(x + hx * s, y - hy, t0), _p(x + hx * s, y - hy, t1), _p(x + hx * s, y + hy, t1), _p(x + hx * s, y + hy, t0), _u * s, farbe)
		_viereck(0, _p(x - hx, y + hy * s, t0), _p(x + hx, y + hy * s, t0), _p(x + hx, y + hy * s, t1), _p(x - hx, y + hy * s, t1), Vector3.UP * s, farbe)


func _flaeche(ring: PackedVector2Array, y: float, farbe: Color) -> void:
	var idx := Geometry2D.triangulate_polygon(ring)
	for i in range(0, idx.size(), 3):
		_dreieck(0, Vector3(ring[idx[i]].x, y, ring[idx[i]].y), Vector3(ring[idx[i + 1]].x, y, ring[idx[i + 1]].y), Vector3(ring[idx[i + 2]].x, y, ring[idx[i + 2]].y), Vector3.UP, farbe)
