class_name AutobahnSchilder
extends RefCounted
## Beschilderung der Autobahnen A 4, A 13 und A 17: Tafeln nach StVO/RWBA, Schilderbrücken, Kragarme, Wechselverkehrszeichen,
## Baken, Kilometertafeln, Streckenverbote. Standorte, Inhalte und Bilder erzeugt tools/autobahn_schilder.py (assets/strasse/autobahn).
## Hier entstehen daraus je Kachel wenige zusammengefasste Netze: Vorderseiten (Atlas mit Reflexfolie) und Stahl.
##
## Lokale Achsen einer Tafel: Vorderseite -Z (dem Verkehr entgegen), +X liegt für den Fahrer links.

const PFAD := "res://assets/strasse/autobahn/"
const ZELLE := 250.0
const WEIT := 1150.0             # Sichtweite großer Tafeln und Schilderbrücken
const KURZ := 380.0              # Baken, Kilometertafeln, Ronden
const ZINK := Color(0.30, 0.31, 0.32)
const ALU := Color(0.17, 0.175, 0.18)
const BETON := Color(0.27, 0.26, 0.245)
const DUNKEL := Color(0.05, 0.05, 0.055)

static var _daten := {}
static var _sperre := Mutex.new()
static var _gezeigt := -99
static var _bereit := false              # Tafelliste geladen (im Kachelfaden), ab dann darf der Hauptfaden sie lesen

var _gel: Terrain
var _bilder: Dictionary
var _atlas: Vector2
var _netze := {}                 # [Zelle, weit] -> Netz
var _koerper: StaticBody3D


class Netz:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var u := PackedVector2Array()
	var c := PackedColorArray()
	var sv := PackedVector3Array()
	var sn := PackedVector3Array()
	var sc := PackedColorArray()

	func dreieck(a: Vector3, b: Vector3, d: Vector3, nor: Vector3, col: Color) -> void:
		# Godot zeigt Dreiecke im Uhrzeigersinn von vorn
		if (b - a).cross(d - a).dot(nor) > 0.0:
			var t := b
			b = d
			d = t
		sv.append_array([a, b, d])
		sn.append_array([nor, nor, nor])
		sc.append_array([col, col, col])

	func viereck(a: Vector3, b: Vector3, d: Vector3, e: Vector3, nor: Vector3, col: Color) -> void:
		dreieck(a, b, d, nor, col)
		dreieck(a, d, e, nor, col)

	## Kasten: Mitte, Achsen, Kantenlängen; oben = Verjüngung der oberen Fläche
	func kasten(m: Vector3, b: Basis, g: Vector3, col: Color, oben := 1.0) -> void:
		var h := g * 0.5
		var p: Array[Vector3] = []
		for y: float in [-1.0, 1.0]:
			var f := oben if y > 0.0 else 1.0
			for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				p.append(m + b * Vector3(q.x * h.x * f, y * h.y, q.y * h.z * f))
		viereck(p[4], p[5], p[6], p[7], b.y, col)
		viereck(p[0], p[1], p[2], p[3], -b.y, col)
		viereck(p[0], p[1], p[5], p[4], -b.z, col)
		viereck(p[1], p[2], p[6], p[5], b.x, col)
		viereck(p[2], p[3], p[7], p[6], b.z, col)
		viereck(p[3], p[0], p[4], p[7], -b.x, col)

	## Rohr mit runden Normalen, oben geschlossen
	func rohr(a: Vector3, e: Vector3, r: float, seiten: int, col: Color) -> void:
		var ax := (e - a).normalized()
		var x := ax.cross(Vector3.RIGHT if absf(ax.x) < 0.9 else Vector3.UP).normalized()
		var y := ax.cross(x)
		for i in seiten:
			var w0 := TAU * float(i) / seiten
			var w1 := TAU * float(i + 1) / seiten
			var n0 := x * cos(w0) + y * sin(w0)
			var n1 := x * cos(w1) + y * sin(w1)
			var p := [a + n0 * r, a + n1 * r, e + n1 * r, e + n0 * r]
			var nn := [n0, n1, n1, n0]
			var ord := [0, 1, 2, 0, 2, 3]
			if ((p[1] - p[0]) as Vector3).cross(p[2] - p[0]).dot(n0 + n1) > 0.0:
				ord = [0, 2, 1, 0, 3, 2]
			for j: int in ord:
				sv.append(p[j])
				sn.append(nn[j])
				sc.append(col)
			dreieck(e, e + n0 * r, e + n1 * r, ax, col)


## Hinzufügen aller Autobahntafeln der Kachel an eltern. Läuft im Bau-Faden der Kachel.
static func bauen(eltern: Node3D, gel: Terrain) -> void:
	var d := _lesen()
	var orte: Array = (d.get("kacheln", {}) as Dictionary).get(kachel(gel), [])
	if orte.is_empty():
		return
	var t0 := Time.get_ticks_usec()
	var s := AutobahnSchilder.new()
	s._gel = gel
	s._bilder = d["bilder"]
	s._atlas = Vector2(d["atlas"][0], d["atlas"][1])
	s._koerper = StaticBody3D.new()
	s._koerper.name = "AutobahnSchilder"
	s._koerper.collision_layer = 1
	for o: Array in orte:
		match String(o[0]):
			"t", "k":
				s._tafel(o)
			"b", "g":
				s._bruecke(o)
	s._fertig(eltern)
	if OS.has_environment("DRESDEN_TRACE"):
		print("  Autobahnschilder %s: %d Standorte, %.1f ms" % [kachel(gel), orte.size(), (Time.get_ticks_usec() - t0) / 1000.0])


## Tafeln und Zeichen der Kacheldaten, die hier durch richtige ersetzt sind: ganze Meter als Schlüssel
static func ersetzt(gel: Terrain) -> Dictionary:
	var aus := {}
	for p: Array in (_lesen().get("weg", {}) as Dictionary).get(kachel(gel), []):
		aus[Vector2i(int(p[0]), int(p[1]))] = true
	return aus


static func kachel(gel: Terrain) -> String:
	return "%d_%d" % [2 * floori((gel.center.x + 411000.0) / 2000.0), 2 * floori((5656200.0 - gel.center.y) / 2000.0)]


static func _lesen() -> Dictionary:
	_sperre.lock()
	if _daten.is_empty() and FileAccess.file_exists(PFAD + "schilder.json"):
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(PFAD + "schilder.json"))
		if j is Dictionary:
			_daten = j
			_bereit = true
	var d := _daten
	_sperre.unlock()
	return d


func _netz(p: Vector3, weit: bool) -> Netz:
	var k := [Vector2i(floori(p.x / ZELLE), floori(p.z / ZELLE)), weit]
	if not _netze.has(k):
		_netze[k] = Netz.new()
	return _netze[k]


## Umriss der Tafel (Mitte im Ursprung): e = Rechteck mit runden Ecken, r = Ronde, p = Pfeilschild
func _umriss(form: String, w: float, h: float) -> PackedVector2Array:
	var a := PackedVector2Array()
	if form == "r":
		for i in 24:
			a.append(Vector2.from_angle(TAU * i / 24.0) * w * 0.5)
	elif form == "p":
		# Spitze zeigt für den Fahrer nach rechts (-X)
		a = PackedVector2Array([Vector2(w * 0.5, h * 0.5), Vector2(-w * 0.3, h * 0.5), Vector2(-w * 0.5, 0), Vector2(-w * 0.3, -h * 0.5), Vector2(w * 0.5, -h * 0.5)])
	else:
		var r := minf(0.12, 0.09 * minf(w, h) + 0.02)
		for e in 4:
			var m := Vector2((w * 0.5 - r) * (1.0 if e in [0, 3] else -1.0), (h * 0.5 - r) * (1.0 if e < 2 else -1.0))
			for i in 4:
				a.append(m + Vector2.from_angle(PI * 0.5 * (float(e) + i / 3.0)) * r)
	return a


## Schildfläche mit Rückseite, Kante und Aussteifung
func _schild(nz: Netz, bild: String, m: Vector3, b: Basis, tief := 0.035) -> Vector2:
	var q: Array = _bilder[bild]
	var w := float(q[4])
	var h := float(q[5])
	var led := bild.begins_with("led")
	var um := _umriss(String(q[6]), w, h)
	var vorn := -b.z
	var col := Color(1.0 if led else 0.0, 1.0 if bild == "led_120" else 0.0, 0)
	var rueck := DUNKEL if led else ALU
	if led:
		tief = 0.32
	var n := um.size()
	var uv := func(p: Vector2) -> Vector2:
		return Vector2(float(q[0]) + (0.5 - p.x / w) * float(q[2]), float(q[1]) + (0.5 - p.y / h) * float(q[3])) / _atlas
	var p0 := m + b * Vector3(um[0].x, um[0].y, 0)
	for i in range(1, n - 1):
		var i1 := i
		var i2 := i + 1
		var p1 := m + b * Vector3(um[i1].x, um[i1].y, 0)
		var p2 := m + b * Vector3(um[i2].x, um[i2].y, 0)
		if (p1 - p0).cross(p2 - p0).dot(vorn) > 0.0:
			i1 = i + 1
			i2 = i
			var t := p1
			p1 = p2
			p2 = t
		nz.v.append_array([p0, p1, p2])
		nz.n.append_array([vorn, vorn, vorn])
		nz.u.append_array([uv.call(um[0]), uv.call(um[i1]), uv.call(um[i2])])
		nz.c.append_array([col, col, col])
		nz.dreieck(p0 + b.z * tief, p1 + b.z * tief, p2 + b.z * tief, b.z, rueck)
	for i in n:
		var e0 := um[i]
		var e1 := um[(i + 1) % n]
		var a0 := m + b * Vector3(e0.x, e0.y, 0)
		var a1 := m + b * Vector3(e1.x, e1.y, 0)
		var mi := (e0 + e1) * 0.5
		nz.viereck(a0, a1, a1 + b.z * tief, a0 + b.z * tief, (b * Vector3(mi.x, mi.y, 0)).normalized(), rueck)
	if w > 1.3 and not led:
		# waagerechte Aussteifungsprofile auf der Rückseite
		var k := maxi(2, roundi(h / 0.75))
		for i in k:
			nz.kasten(m + b * Vector3(0, -h * 0.5 + h * (i + 0.5) / k, tief + 0.03), b, Vector3(w - 0.24, 0.07, 0.06), ALU * 0.92)
	return Vector2(w, h)


func _stoss(m: Vector3, b: Basis, g: Vector3) -> void:
	var f := BoxShape3D.new()
	f.size = g
	var c := CollisionShape3D.new()
	c.shape = f
	c.transform = Transform3D(b, m)
	_koerper.add_child(c)


## [art, bild, x, z, gier, Fahrbahnhöhe, Unterkante über Fahrbahn, Pfostenzahl]
func _tafel(o: Array) -> void:
	var bild := String(o[1])
	var x := float(o[2])
	var z := float(o[3])
	var b := Basis(Vector3.UP, float(o[4]))
	var fahr := float(o[5])
	var unter := float(o[6])
	var gross := String(o[0]) == "t"
	var w := float(_bilder[bild][4])
	var h := float(_bilder[bild][5])
	var pf: Array[float] = [0.0]
	if int(o[7]) == 2:
		pf = [-0.31 * w, 0.31 * w]
	if gross and w > 6.0:
		pf.append(0.0)
	# In Einschnitten steigt der Boden hinter der Fahrbahn an: Die Tafel bleibt so weit über ihm wie an der freien Strecke
	var boden: Array[float] = []
	var hoch := -INF
	for px in pf:
		var q := Vector3(x, 0, z) + b * Vector3(px, 0, 0)
		var y := _gel.height_at(q.x, q.z)
		# auf Brücken steht der Pfosten auf der Kappe, nicht im Tal darunter
		if fahr - y > 4.0:
			y = fahr - 0.2
		boden.append(y)
		hoch = maxf(hoch, y)
	var u := maxf(fahr + unter, hoch + (1.0 if gross else minf(unter, 1.4)))
	var m := Vector3(x, u + h * 0.5, z)
	var nz := _netz(m, gross)
	_schild(nz, bild, m, b)
	var r := (0.10 if h * w > 9.0 else 0.08) if gross else 0.038
	for i in pf.size():
		var f := Vector3(x, 0, z) + b * Vector3(pf[i], 0, (0.095 + r) if gross else (0.035 + r + (0.33 if bild.begins_with("led") else 0.0)))
		var oben := u + h - 0.06
		if not gross and o[7] == 1 and bild.begins_with("v_"):
			oben = u + h * 0.85
		nz.rohr(Vector3(f.x, boden[i] - 0.5, f.z), Vector3(f.x, oben, f.z), r, 10 if gross else 7, ZINK)
		if gross:
			nz.kasten(Vector3(f.x, boden[i] - 0.06, f.z), b, Vector3(0.62, 0.36, 0.62), BETON)
		_stoss(Vector3(f.x, (boden[i] + oben) * 0.5, f.z), b, Vector3(r * 2.0, oben - boden[i], r * 2.0))


## Schilderbrücke ("b") oder Kragarm ("g"): [art, x0, z0, x1, z1, Fahrbahnhöhe, gier, [[bild, Abstand vom linken Ende, Unterkante(, gier)], …]]
## Kastenprofile, feuerverzinkt, mit Laufsteg und Geländer, wie an der A 4 in Dresden
func _bruecke(o: Array) -> void:
	var voll := String(o[0]) == "b"
	var p0 := Vector3(float(o[1]), 0, float(o[2]))
	var p1 := Vector3(float(o[3]), 0, float(o[4]))
	var fahr := float(o[5])
	var b := Basis(Vector3.UP, float(o[6]))
	var quer := (p1 - p0).normalized()
	var lang := p0.distance_to(p1)
	var achse := Basis(quer, Vector3.UP, quer.cross(Vector3.UP))
	var tafeln: Array = o[7]
	var hoehe := 0.0
	for t: Array in tafeln:
		hoehe = maxf(hoehe, float(t[2]) + float(_bilder[String(t[0])][5]) * 0.52)
	var d := 0.55 if lang > 17.0 else 0.46           # Kantenlänge des Riegels
	var yr := fahr + hoehe
	var nz := _netz((p0 + p1) * 0.5, true)
	var rueck := b.z * 0.52                          # Riegel hinter den Tafeln
	var mitte := (p0 + p1) * 0.5 + rueck
	nz.kasten(Vector3(mitte.x, yr, mitte.z), achse, Vector3(lang + (d if voll else d * 0.5), d, d), ZINK)
	# Stoßlaschen am Riegel
	for i in range(1, int(lang / 5.0)):
		var q := p0 + quer * (lang * i / int(lang / 5.0)) + rueck
		nz.kasten(Vector3(q.x, yr, q.z), achse, Vector3(0.05, d + 0.12, d + 0.12), ZINK * 0.9)
	for p: Vector3 in ([p0, p1] if voll else [p1]):
		var f := p + rueck
		var y := _gel.height_at(f.x, f.z)
		if fahr - y > 4.0:
			y = fahr - 0.2                           # Kappe der Brücke
		var l := yr + d * 0.5 - y
		nz.kasten(Vector3(f.x, y + l * 0.5, f.z), achse, Vector3(0.52, l, 0.52), ZINK * 0.97, 0.80)
		nz.kasten(Vector3(f.x, yr + d * 0.5 + 0.02, f.z), achse, Vector3(0.60, 0.04, 0.60), ZINK * 0.9)
		nz.kasten(Vector3(f.x, y + 0.30, f.z), achse, Vector3(0.80, 0.05, 0.80), ZINK * 0.9)
		nz.kasten(Vector3(f.x, y + 0.02, f.z), achse, Vector3(1.5, 0.52, 1.5), BETON)
		_stoss(Vector3(f.x, y + l * 0.5, f.z), achse, Vector3(0.55, l, 0.55))
	if voll:
		# Laufsteg auf dem Riegel, Geländer beidseits
		var yo := yr + d * 0.5
		nz.kasten(Vector3(mitte.x, yo + 0.03, mitte.z), achse, Vector3(lang, 0.05, 0.85), ZINK * 0.8)
		var n := maxi(2, int(ceil(lang / 2.0)))
		for s: float in [-0.40, 0.40]:
			for y: float in [0.55, 1.05]:
				nz.kasten(Vector3(mitte.x, yo + y, mitte.z) + achse.z * s, achse, Vector3(lang, 0.045, 0.045), ZINK)
			for i in n + 1:
				var q := p0 + quer * (lang * i / n) + rueck + achse.z * s
				nz.kasten(Vector3(q.x, yo + 0.54, q.z), achse, Vector3(0.045, 1.06, 0.045), ZINK)
	for t: Array in tafeln:
		var bild := String(t[0])
		var w := float(_bilder[bild][4])
		var h := float(_bilder[bild][5])
		var bt := Basis(Vector3.UP, float(t[3])) if t.size() > 3 else b      # Gegenrichtung an derselben Schilderbrücke
		var c := p0 + quer * float(t[1]) + rueck - bt.z * 0.52
		var m := Vector3(c.x, fahr + float(t[2]) + h * 0.5, c.z)
		_schild(nz, bild, m, bt)
		for s: float in [-0.32, 0.32]:
			nz.kasten(m + bt * Vector3(w * s, 0, 0.175), bt, Vector3(0.10, h - 0.10, 0.13), ZINK * 0.9)


## Wechselverkehrszeichen stellen: km/h oder AutobahnTempo.FREE (dunkel). Aufruf in main.gd.
static func zeigen(tempo: int) -> void:
	if tempo == _gezeigt or not _bereit:
		return
	var s := _stoff(true) as ShaderMaterial
	var b: Dictionary = _daten.get("bilder", {})
	var feld := "led_%d" % tempo
	var da := b.has(feld) and b.has("led_120")
	if da:
		var at := Vector2(float(_daten["atlas"][0]), float(_daten["atlas"][1]))
		s.set_shader_parameter("wechsel", (Vector2(b[feld][0], b[feld][1]) - Vector2(b["led_120"][0], b["led_120"][1])) / at)
	s.set_shader_parameter("wechsel_an", 1.0 if da else 0.0)
	_gezeigt = tempo


static func _stoff(schild: bool) -> Material:
	var k := "autobahn_schild" if schild else "autobahn_zink"
	var m := StreetLife._cache_get(k)
	if m != null:
		return m
	if schild:
		var s := ShaderMaterial.new()
		s.shader = load("res://shaders/autobahn_schild.gdshader")
		s.set_shader_parameter("atlas", load(PFAD + "schilder.png"))
		return StreetLife._cache_put(k, s)
	var z := StandardMaterial3D.new()
	z.vertex_color_use_as_albedo = true
	z.metallic = 0.35
	z.roughness = 0.52
	return StreetLife._cache_put(k, z)


func _fertig(eltern: Node3D) -> void:
	for k: Array in _netze:
		var nz: Netz = _netze[k]
		var mesh := ArrayMesh.new()
		for teil in 2:
			var a := []
			a.resize(Mesh.ARRAY_MAX)
			a[Mesh.ARRAY_VERTEX] = nz.v if teil == 0 else nz.sv
			a[Mesh.ARRAY_NORMAL] = nz.n if teil == 0 else nz.sn
			a[Mesh.ARRAY_COLOR] = nz.c if teil == 0 else nz.sc
			if teil == 0:
				a[Mesh.ARRAY_TEX_UV] = nz.u
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
			Ladetakt.netz(a)
			mesh.surface_set_material(teil, _stoff(teil == 0))
		var mi := MeshInstance3D.new()
		mi.name = "Schilder_%d_%d_%s" % [k[0].x, k[0].y, "weit" if k[1] else "nah"]
		mi.mesh = mesh
		mi.visibility_range_end = RenderUtil.cell_range(WEIT if k[1] else KURZ, RenderUtil.mesh_half(mesh))
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if not k[1]:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		eltern.add_child(mi)
	eltern.add_child(_koerper)
