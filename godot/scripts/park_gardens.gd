extends RefCounted
## Geschnittene Hecken und Zierbeete in Schlossgärten (assets/models/vegetation/garten_*.json, erzeugt mit tools/parkgarten.py).
##
## hecken: Linien mit Höhe und Breite; "schnitt" = Wand mit ebenen Flächen (schnitt_hoch, schnitt_tief), "buchs" = niedrige Kante
## silber: Linien aus Heiligenkraut · baender: Blumenbänder im Rasen · tuffs: Polster der Zierbeete · flaechen: runde Blumenbeete
## einzel: [Modell, x, z] für große Einzelpflanzen · baeume: [x, z, Höhe, Kronenradius, x, z im Laserscan] für versetzte Bäume
## mulch: [x, z, Radius] für runde Pflanzflächen aus Rindenmulch mit schmaler Steinkante (Kamelie, Radius nach Foto geschätzt)
## hecken() und beete() kennen keinen Ort: Vorgärten nutzen dieselben Funktionen mit eigenen Linien. Beide laufen im Kachel-Thread und
## füllen einen gemeinsamen Knoten (garten_lod.gd), der die Stücke rund um die Kamera zeigt.

const DATEIEN := ["garten_pillnitz.json"]
const GartenLod := preload("res://scripts/garten_lod.gd")
const PARKFELD := 125.0                        # Fernfelder im Park; dort stehen die Hecken so dicht, dass kleinere Felder Dreiecke sparen
const HOCH := Vector3(1.0, 2.8, 1.2)           # Maße der Heckenstücke, wie in tools/blender/veg_trees.py
const TIEF := Vector3(1.0, 1.3, 0.7)
const BUCHS := Vector3(0.5, 0.31, 0.32)
const SILBER := Vector3(0.5, 0.36, 0.44)
const SPERRT := 0.9                            # ab dieser Höhe kommt man nicht durch die Hecke
const SICHT_BLUMEN := 130.0
const SICHT_SCHATTEN := 160.0
const BEETPFLANZE := -1.0                      # Schicht in _pflanze: eigenes Kartenpaar statt des Grasatlas

static var _daten := {}
static var _karte: ShaderMaterial
static var _netz: ArrayMesh
static var _erdstoff: ShaderMaterial
static var _quader: ArrayMesh
static var _polster: ArrayMesh
static var _polsterstoff: ShaderMaterial


static func release() -> void:
	_karte = null
	_netz = null
	_erdstoff = null
	_quader = null
	_polster = null
	_polsterstoff = null


static func daten(datei: String) -> Dictionary:
	if not _daten.has(datei):
		var f := TreeModels.DIR + datei
		_daten[datei] = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else {}
	return _daten[datei]


## Alles, was in dieser Kachel liegt. Läuft im Kachel-Thread (dressing.gd _trees), bevor der Knoten im Szenenbaum hängt
static func build(eltern: Node3D, t: Terrain) -> void:
	for datei: String in DATEIEN:
		var d := daten(datei)
		if d.is_empty() or not t.contains(float(d["hecken"][0]["punkte"][0][0]), float(d["hecken"][0]["punkte"][0][1])):
			continue
		var knoten := Node3D.new()
		knoten.name = datei.get_basename().to_pascal_case()
		eltern.add_child(knoten)
		var lod := _lod(knoten, PARKFELD)
		hecken(knoten, t, d["hecken"])
		var stuecke := {}
		var koerper := {}
		for linie: Array in d.get("silber", []):
			_reihe(stuecke, koerper, [], t, _linie(linie), "heilig_a", SILBER, 0.36, 0.44)
		for m: String in stuecke:
			lod.stuecke(m, stuecke[m], 260.0, false, koerper[m])
		_tuffs(lod, t, d.get("tuffs", []))
		for e: Array in d.get("einzel", []):
			_einzelpflanze(knoten, t, e[0], Vector2(e[1], e[2]))
		var blumen := [[], []]
		var erde := SurfaceTool.new()
		erde.begin(Mesh.PRIMITIVE_TRIANGLES)
		erde.set_color(Color.WHITE)                # legt fest, dass jeder Punkt eine Farbe trägt; nur die Steinkante braucht sie
		for m: Array in d.get("mulch", []):
			_mulch(erde, t, Vector2(m[0], m[1]), float(m[2]))
		for b: Dictionary in d.get("baender", []):
			_band(blumen, erde, t, b)
		for f: Dictionary in d.get("flaechen", []):
			_rundbeet(blumen, erde, t, f)
		_pflanzen(lod, blumen, SICHT_BLUMEN)
		_erde(lod, t, erde)


## Bäume versetzen, die der Laserscan in ein Haus stellt. Ein neuer Eintrag statt einer Verschiebung: Der alte fehlt vielleicht schon, weil
## das Haus seine Grundfläche räumt. Läuft im Kachel-Thread vor allen anderen Baumschritten
static func baeume(t: Terrain, trees: Array) -> void:
	for datei: String in DATEIEN:
		for b: Array in daten(datei).get("baeume", []):
			var neu := Vector2(b[0], b[1])
			if not t.contains(neu.x, neu.y):
				continue
			var alt := Vector2(b[4], b[5])
			for i in range(trees.size() - 1, -1, -1):
				var p := Vector2(trees[i][0], trees[i][1])
				if p.distance_squared_to(alt) < 1.0 or p.distance_squared_to(neu) < 1.0:
					trees.remove_at(i)
			trees.append([neu.x, neu.y, t.height_at(neu.x, neu.y), float(b[2]), 0, float(b[3]), "", true])


## Der Knoten, der alle Stücke unter knoten verwaltet; feld gilt nur beim ersten Aufruf
static func _lod(knoten: Node3D, feld := 250.0) -> GartenLod:
	for c in knoten.get_children():
		if c is GartenLod:
			return c
	var lod := GartenLod.new()
	lod.feld = feld
	knoten.add_child(lod)
	return lod


static func _linie(punkte: Array) -> PackedVector2Array:
	var l := PackedVector2Array()
	for p: Array in punkte:
		l.append(Vector2(p[0], p[1]))
	return l


static func _boden(t: Terrain, p: Vector2, y := 0.0) -> Vector3:
	return Vector3(p.x, t.height_at(p.x, p.y) + y, p.y)


## Hecken aus [{art, hoehe, breite, punkte}] als Detailstufen, mit Schattenkörper und ab SPERRT mit fester Form. sicht = Meter, ab denen
## sie verschwinden; niedrige Hecken in Wohnstraßen brauchen weniger als die Wände eines Parks
static func hecken(knoten: Node3D, t: Terrain, liste: Array, sicht := 700.0) -> void:
	var stuecke := {}
	var koerper := {}
	var schatten: Array = []
	var wand := PackedVector3Array()
	for h: Dictionary in liste:
		var l := _linie(h["punkte"])
		var hoch := float(h["hoehe"])
		var breit := float(h["breite"])
		if h["art"] == "buchs":
			_reihe(stuecke, koerper, schatten, t, l, "beetkante_a", BUCHS, hoch, breit)
		elif hoch >= 2.0:
			_reihe(stuecke, koerper, schatten, t, l, "schnitt_hoch", HOCH, hoch, breit)
		else:
			_reihe(stuecke, koerper, schatten, t, l, "schnitt_tief", TIEF, hoch, breit)
		if hoch >= SPERRT:
			_wand(wand, t, l, hoch, breit)
	var lod := _lod(knoten)
	for m: String in stuecke:
		lod.stuecke(m, stuecke[m], minf(sicht, 200.0) if m == "beetkante_a" else sicht, false, koerper[m])
	# Schatten wirft ein schlichter Quader je Abschnitt. Das gröbste Netz täte es nur bis 28 m, bei drei Meter hohen Wänden fiele
	# der Wechsel auf
	lod.fern("schatten", schatten, _wuerfel(), null, SICHT_SCHATTEN, true)
	if not wand.is_empty():
		var body := StaticBody3D.new()
		body.collision_layer = 1
		var cs := CollisionShape3D.new()
		var form := ConcavePolygonShape3D.new()
		form.backface_collision = true
		form.set_faces(wand)
		cs.shape = form
		body.add_child(cs)
		knoten.add_child(body)


## Richtungswechsel an der Ecke i als Verlängerung der Stücke, damit sich die Außenflächen dort treffen; -1 = freies Ende
static func _ecke(l: PackedVector2Array, i: int, breit: float) -> float:
	var n := l.size()
	var zu := n > 3 and l[0].distance_to(l[n - 1]) < 0.05
	if (i == 0 or i == n - 1) and not zu:
		return -1.0
	var vor := l[i] - l[i - 1 if i > 0 else n - 2]
	var nach := l[i + 1 if i < n - 1 else 1] - l[i]
	return breit * 0.5 * minf(tan(absf(vor.angle_to(nach)) * 0.5), 1.0)


static func _reihe(stuecke: Dictionary, koerper: Dictionary, schatten: Array, t: Terrain, l: PackedVector2Array, modell: String, mass: Vector3, hoch: float, breit: float) -> void:
	for i in l.size() - 1:
		var d := l[i + 1] - l[i]
		if d.length() < 0.02:
			continue
		var r := d.normalized()
		var e0 := _ecke(l, i, breit)
		var e1 := _ecke(l, i + 1, breit)
		var a := l[i] - r * maxf(e0, 0.0)
		var b := l[i + 1] + r * maxf(e1, 0.0)
		var lang := a.distance_to(b)
		var n := maxi(1, roundi(lang / mass.x))
		for j in n:
			_stueck(stuecke, t, a + r * lang * j / n, a + r * lang * (j + 1) / n, modell, mass, hoch, breit, 1.05)
		# Ein quer gestelltes Stück schließt das freie Ende. Es ist um eine Kartenlänge kürzer als die Hecke breit, sonst stehen seine
		# Zweige als senkrechter Grat aus den Seiten
		var kurz := 1.0 - minf((0.11 if modell == "beetkante_a" or modell == "heilig_a" else 0.20) / breit, 0.45)
		var q := r.orthogonal() * breit * 0.5
		var tief := minf(mass.z * 0.5, lang * 0.5)
		if e0 < 0.0:
			_stueck(stuecke, t, a + r * tief - q, a + r * tief + q, modell, mass, hoch, tief * 2.0, kurz)
		if e1 < 0.0:
			_stueck(stuecke, t, b - r * tief - q, b - r * tief + q, modell, mass, hoch, tief * 2.0, kurz)
		# Körper für die Ferne knapp innerhalb des Laubs, Schattenkörper noch kleiner, sonst läge die Außenfläche im eigenen Schatten
		var m := maxi(1, ceili(lang / 8.0))
		if not koerper.has(modell):
			koerper[modell] = []
		for j in m:
			var p0 := a + r * lang * j / m
			var p1 := a + r * lang * (j + 1) / m
			koerper[modell].append(_lage(t, p0, p1, Vector3.ONE, hoch, breit - 0.04))
			if hoch > 0.25 and breit > 0.3:
				schatten.append(_lage(t, p0, p1, Vector3.ONE, hoch - 0.06, breit - 0.16))


static func _stueck(stuecke: Dictionary, t: Terrain, p: Vector2, q: Vector2, modell: String, mass: Vector3, hoch: float, breit: float, laenger: float) -> void:
	var m := (p + q) * 0.5
	var zufall := TreeModels.hash01(m.x, m.y)
	# Die niedrige Kante ist von Hand geschnitten und wächst ungleich, eine hohe Wand wirkte mit solchen Stufen verwahrlost
	var streu := 0.07 if modell == "beetkante_a" else 0.01
	var xf := _lage(t, p, q, mass, hoch * lerpf(1.0 - streu, 1.0 + streu, fposmod(zufall * 7.3, 1.0)), breit * lerpf(1.0 - streu, 1.0, fposmod(zufall * 23.9, 1.0)))
	xf.basis.x *= laenger
	if zufall > 0.5:                           # halb herum gedreht, damit sich das Stück nicht sichtbar wiederholt
		xf.basis.x = -xf.basis.x
		xf.basis.z = -xf.basis.z
	if not stuecke.has(modell):
		stuecke[modell] = []
	stuecke[modell].append(xf)


## Stück von p nach q. Es folgt dem Gefälle durch Scherung, die Seiten bleiben senkrecht und die Oberkante läuft ohne Stufen durch
static func _lage(t: Terrain, p: Vector2, q: Vector2, mass: Vector3, hoch: float, breit: float) -> Transform3D:
	var a := _boden(t, p, -0.03)
	var b := _boden(t, q, -0.03)
	var r := (q - p).normalized()
	return Transform3D(Basis((b - a) / mass.x, Vector3(0.0, hoch / mass.y, 0.0), Vector3(-r.y, 0.0, r.x) * (breit / mass.z)), (a + b) * 0.5)


static func _wand(wand: PackedVector3Array, t: Terrain, l: PackedVector2Array, hoch: float, breit: float) -> void:
	for i in l.size() - 1:
		var d := l[i + 1] - l[i]
		if d.length() < 0.02:
			continue
		var r := d.normalized()
		var q := Vector2(-r.y, r.x) * breit * 0.5
		var a0 := l[i] - r * maxf(_ecke(l, i, breit), 0.0)
		var b0 := l[i + 1] + r * maxf(_ecke(l, i + 1, breit), 0.0)
		var m := maxi(1, ceili(a0.distance_to(b0) / 6.0))
		for j in m:
			var p0 := a0.lerp(b0, float(j) / m)
			var p1 := a0.lerp(b0, float(j + 1) / m)
			var rand := [[p0 + q, p1 + q], [p1 - q, p0 - q]]
			if j == 0:
				rand.append([p0 - q, p0 + q])
			if j == m - 1:
				rand.append([p1 + q, p1 - q])
			for k: Array in rand:
				var u := _boden(t, k[0], -0.05)
				var v := _boden(t, k[1], -0.05)
				var hinauf := Vector3(0.0, hoch, 0.0)
				wand.append_array(PackedVector3Array([u, v + hinauf, v, u, u + hinauf, v + hinauf]))


static func _wuerfel() -> ArrayMesh:
	if _quader == null:
		var b := BoxMesh.new()
		b.size = Vector3.ONE
		var st := SurfaceTool.new()
		st.append_from(b, 0, Transform3D(Basis(), Vector3(0.0, 0.5, 0.0)))
		_quader = st.commit()
		Ladetakt.menge(Ladetakt.NETZ * 2)
	return _quader


static func _tuffs(lod: GartenLod, t: Terrain, liste: Array) -> void:
	# [x, z, Durchmesser, Art]: 0 = dunkles purpurnes Laub, 1 = graues Polster. Modell: 0,84 m breit, 0,55 m hoch
	var gruppen := {}
	for e: Array in liste:
		var p := Vector2(e[0], e[1])
		var r := TreeModels.hash01(p.x, p.y)
		var g := float(e[2]) / 0.84 * lerpf(0.94, 1.08, r)
		var k := "polster_rot" if int(e[3]) == 0 else "polster_grau"
		if not gruppen.has(k):
			gruppen[k] = []
		gruppen[k].append(Transform3D(Basis(Vector3.UP, r * TAU) * Basis.from_scale(Vector3(g, g, g)), _boden(t, p, -0.03)))
	for k: String in gruppen:
		lod.stuecke(k, gruppen[k], 200.0, true)


## Eine große Pflanze mit eigenen Detailstufen, etwa die Pillnitzer Kamelie. Schatten wirft das gröbste Netz, auf jede Entfernung
static func _einzelpflanze(knoten: Node3D, t: Terrain, modell: String, p: Vector2) -> void:
	var lods := TreeModels.raw_lods(modell)
	for l in lods.size():
		var mi := MeshInstance3D.new()
		mi.mesh = lods[l]
		mi.material_override = TreeModels.einzel_material(l)
		mi.position = _boden(t, p, -0.05)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if l == 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = [40.0, 85.0, 900.0][l]
		knoten.add_child(mi)
	# Stamm als feste Form, unter der Krone kann man stehen
	var body := StaticBody3D.new()
	body.collision_layer = 1
	var cs := CollisionShape3D.new()
	var rund := CylinderShape3D.new()
	rund.radius = 0.6
	rund.height = 2.4
	cs.shape = rund
	cs.position = _boden(t, p, 1.1)
	body.add_child(cs)
	knoten.add_child(body)


## Punkte alle höchstens s Meter mit gemittelter Querrichtung: [Ort, Querrichtung mit Gehrung, Lauflänge]
static func _teilen(l: PackedVector2Array, s: float) -> Array:
	var out: Array = []
	var n := l.size()
	var zu := n > 3 and l[0].distance_to(l[n - 1]) < 0.05
	var lauf := 0.0
	for i in n:
		var r0 := (l[i] - l[i - 1]).normalized() if i > 0 else ((l[0] - l[n - 2]).normalized() if zu else (l[1] - l[0]).normalized())
		var r1 := (l[i + 1] - l[i]).normalized() if i < n - 1 else ((l[1] - l[0]).normalized() if zu else r0)
		var q0 := Vector2(-r0.y, r0.x)
		var m := (q0 + Vector2(-r1.y, r1.x)).normalized()
		out.append([l[i], m / maxf(m.dot(q0), 0.4), lauf])
		if i < n - 1:
			var lang := l[i].distance_to(l[i + 1])
			var k := maxi(1, ceili(lang / s))
			for j in range(1, k):
				out.append([l[i].lerp(l[i + 1], float(j) / k), Vector2(-r1.y, r1.x), lauf + lang * j / k])
			lauf += lang
	return out


static func _band(blumen: Array, erde: SurfaceTool, t: Terrain, b: Dictionary) -> void:
	var l := _linie(b["punkte"])
	var breit := float(b["breite"])
	var art := String(b["art"])
	var mitte := Vector2(b["mitte"][0], b["mitte"][1]) if b.has("mitte") else Vector2.ZERO
	# Erde leicht gewölbt: am Rand eben mit dem Rasen, in der Mitte 7 cm höher, damit keine Halme durchkommen
	var st := _teilen(l, 0.8)
	for i in st.size() - 1:
		for seite: float in [-1.0, 1.0]:
			var p0: Vector2 = st[i][0]
			var p1: Vector2 = st[i + 1][0]
			var r0: Vector2 = p0 + st[i][1] * breit * 0.5 * seite
			var r1: Vector2 = p1 + st[i + 1][1] * breit * 0.5 * seite
			var e := [_boden(t, p0, 0.07), _boden(t, p1, 0.07), _boden(t, r1, 0.015), _boden(t, r0, 0.015)]
			for k: int in ([0, 1, 2, 0, 2, 3] if seite > 0.0 else [0, 2, 1, 0, 3, 2]):
				erde.set_normal(Vector3.UP)
				erde.set_uv2(Vector2(4.0, 2.0))            # Bauteil Beeterde in garden.gdshader
				erde.set_uv(Vector2(e[k].x, e[k].z))
				erde.add_vertex(e[k])
	var hohe := art == "stauden"
	var abstand := 0.30 if hohe else 0.20
	var reihen := maxi(1, roundi((breit - 0.10) / (abstand * 0.85)))
	var punkte := _teilen(l, abstand)
	for i in punkte.size():
		var p: Vector2 = punkte[i][0]
		var quer: Vector2 = punkte[i][1]
		for j in reihen:
			var s := (j + 0.5) / reihen - 0.5
			var o := p + quer * (s * (breit - 0.08)) + Vector2(-quer.y, quer.x) * abstand * (0.5 if j % 2 == 1 else 0.0)
			var r := TreeModels.hash01(o.x * 3.1, o.y * 1.7)
			var r2 := fposmod(r * 13.7, 1.0)
			o += Vector2(r - 0.5, r2 - 0.5) * 0.06
			var schicht := BEETPFLANZE
			var farbe := 3.0
			var gross := Vector2(lerpf(0.31, 0.38, fposmod(r * 5.3, 1.0)), lerpf(0.26, 0.33, r2))
			match art:
				"band":
					# vom Rundweg nach außen: rot, orange, gelb. Die Grenzen verlaufen über etwa einen Meter
					var w := clampf((p.distance_to(mitte) - 29.0) / 22.0, 0.0, 1.0) + (r - 0.5) * 0.06
					farbe = 2.0 if w < 0.38 else (5.0 if w < 0.74 else 3.0)
				"stauden":
					# Gruppen von gut einem Meter Länge je Sorte, dazwischen Gräser
					var sorte := TreeModels.hash01(floorf(float(punkte[i][2]) / 1.3) * 7.7, floorf(s * 2.0 + 1.0) * 3.3)
					farbe = 4.0 if sorte < 0.42 else (1.0 if sorte < 0.74 else 2.0)
					gross = Vector2(0.44, lerpf(0.42, 0.62, r2))
					if r > 0.86:
						schicht = 3.0
						farbe = 0.0
						gross = Vector2(0.50, lerpf(0.60, 0.85, r2))
				"saum":
					farbe = 4.0
					gross = Vector2(lerpf(0.24, 0.31, fposmod(r * 5.3, 1.0)), lerpf(0.15, 0.21, r2))
				_:
					gross = Vector2(lerpf(0.27, 0.34, fposmod(r * 5.3, 1.0)), lerpf(0.19, 0.25, r2))
			_pflanze(blumen, t, o, r, r2, schicht, farbe, gross)


static func _rundbeet(blumen: Array, erde: SurfaceTool, t: Terrain, f: Dictionary) -> void:
	var c := Vector2(f["mitte"][0], f["mitte"][1])
	var l := _linie(f["umriss"])
	var radius := l[0].distance_to(c)
	var woelb := func(p: Vector2) -> Vector3: return _boden(t, p, 0.015 + 0.22 * (1.0 - pow(p.distance_to(c) / radius, 2.0)))
	for i in l.size():
		var a := l[i]
		var b := l[(i + 1) % l.size()]
		for k in 3:
			var u := k / 3.0
			var v := (k + 1) / 3.0
			var e := [woelb.call(c.lerp(a, u)), woelb.call(c.lerp(a, v)), woelb.call(c.lerp(b, v)), woelb.call(c.lerp(b, u))]
			for q: int in ([0, 1, 2, 0, 2, 3] if (a - c).cross(b - c) > 0.0 else [0, 2, 1, 0, 3, 2]):
				erde.set_normal(Vector3.UP)
				erde.set_uv2(Vector2(4.0, 2.0))
				erde.set_uv(Vector2(e[q].x, e[q].z))
				erde.add_vertex(e[q])
	# in Ringen gepflanzt: gelb, in der Mitte ein roter Stern mit acht Spitzen
	var ring := 0.12
	while ring < radius - 0.15:
		var n := maxi(1, roundi(TAU * ring / 0.25))
		for i in n:
			var w := TAU * (i + 0.5 * (roundi(ring / 0.25) % 2)) / n
			var p := c + Vector2(cos(w), sin(w)) * ring
			var r := TreeModels.hash01(p.x * 3.1, p.y * 1.7)
			var r2 := fposmod(r * 13.7, 1.0)
			var stern := lerpf(2.3, 0.9, absf(fposmod(w / (TAU / 8.0), 1.0) * 2.0 - 1.0))
			var o: Vector3 = woelb.call(p)
			_pflanze(blumen, t, p, r, r2, BEETPFLANZE, 2.0 if ring < stern else 3.0, Vector2(0.36, lerpf(0.24, 0.30, r2)), o.y)
		ring += 0.25


## Kleine gemischte Beete wie in Vorgärten: ringe = [[[x, z], …], …]. Stauden und Gräser in Gruppen, dazwischen niedrige Sträucher und
## offene Erde. ANNAHME: Die Bepflanzung ist frei gewählt, aus den Daten ist nur die Fläche bekannt
static func beete(knoten: Node3D, t: Terrain, ringe: Array, sicht := 90.0) -> void:
	var lod := _lod(knoten)
	var blumen := [[], []]
	var strauch: Array = []
	var erden := {}                            # Feld -> SurfaceTool, damit nicht die Erde der ganzen Kachel an einem Netz hängt
	for ring: Array in ringe:
		var l := _linie(ring)
		if l.size() > 3 and l[0].distance_to(l[l.size() - 1]) < 0.05:
			l.remove_at(l.size() - 1)
		if l.size() < 3:
			continue
		var k := Vector2i((l[0] / lod.feld).floor())
		if not erden.has(k):
			erden[k] = SurfaceTool.new()
			erden[k].begin(Mesh.PRIMITIVE_TRIANGLES)
		_erdflaeche(erden[k], t, l)
		var hof := Rect2(l[0], Vector2.ZERO)
		for p in l:
			hof = hof.expand(p)
		var innen := Geometry2D.offset_polygon(l, -0.18)
		var kern := Geometry2D.offset_polygon(l, -0.50)
		if innen.is_empty() or Geometry2D.is_polygon_clockwise(innen[0]) != Geometry2D.is_polygon_clockwise(l):
			continue
		for i in int(hof.size.x / 0.36) + 1:
			for j in int(hof.size.y / 0.36) + 1:
				var p := hof.position + Vector2(i + 0.5 * (j % 2), j) * 0.36
				var r := TreeModels.hash01(p.x * 3.1, p.y * 1.7)
				var r2 := fposmod(r * 13.7, 1.0)
				p += Vector2(r - 0.5, r2 - 0.5) * 0.20
				if not Geometry2D.is_point_in_polygon(p, innen[0]) or r < 0.22:
					continue
				if r > 0.90 and not kern.is_empty() and Geometry2D.is_point_in_polygon(p, kern[0]):
					var g := lerpf(0.45, 0.75, r2)
					strauch.append(Transform3D(Basis(Vector3.UP, r2 * TAU) * Basis.from_scale(Vector3(g, g, g)), _boden(t, p, -0.03)))
					continue
				# je Sorte eine Gruppe von gut einem Meter
				var sorte := TreeModels.hash01(floorf(p.x / 1.2) * 7.7, floorf(p.y / 1.2) * 3.3)
				if sorte > 0.80:
					_pflanze(blumen, t, p, r, r2, 3.0, 0.0, Vector2(0.42, lerpf(0.45, 0.70, r2)))
				else:
					_pflanze(blumen, t, p, r, r2, BEETPFLANZE, 1.0 + floorf(sorte / 0.80 * 3.99), Vector2(0.38, lerpf(0.28, 0.46, r2)))
	lod.stuecke("strauch_b", strauch, 120.0)
	_pflanzen(lod, blumen, sicht)
	for e: SurfaceTool in erden.values():
		_erde(lod, t, e)


static func _mulch(erde: SurfaceTool, t: Terrain, c: Vector2, radius: float) -> void:
	const TEILE := 48
	var ring := PackedVector2Array()
	for i in TEILE:
		ring.append(c + Vector2.from_angle(TAU * i / TEILE) * radius)
	GroundCover.haeuser_sperren(t, [[Array(ring).map(func(p: Vector2) -> Array: return [p.x, p.y])]])
	_erdflaeche(erde, t, ring)
	# Kante 12 cm breit, 3 cm über dem Mulch: innen senkrecht, oben eben, außen bis unter den Kies
	erde.set_color(Color(0.50, 0.49, 0.47))
	erde.set_uv2(Vector2(0.0, 0.0))
	var profil := [[0.0, 0.0], [0.0, 0.06], [0.12, 0.06], [0.12, -0.05]]
	for i in TEILE:
		var r0 := Vector2.from_angle(TAU * i / TEILE)
		var r1 := Vector2.from_angle(TAU * (i + 1) / TEILE)
		for k in 3:
			var u: Array = profil[k]
			var v: Array = profil[k + 1]
			var e := [_boden(t, c + r0 * (radius + u[0]), u[1]), _boden(t, c + r1 * (radius + u[0]), u[1]), _boden(t, c + r1 * (radius + v[0]), v[1]), _boden(t, c + r0 * (radius + v[0]), v[1])]
			var aussen := Vector3(r0.x + r1.x, 0.0, r0.y + r1.y).normalized()
			var n: Vector3 = [-aussen, Vector3.UP, aussen][k]
			for q: int in ([0, 1, 2, 0, 2, 3] if (e[1] - e[0]).cross(e[2] - e[0]).dot(n) < 0.0 else [0, 2, 1, 0, 3, 2]):
				erde.set_normal(n)
				erde.set_uv(Vector2(e[q].x, e[q].z))
				erde.add_vertex(e[q])
	erde.set_color(Color.WHITE)


static func _erdflaeche(erde: SurfaceTool, t: Terrain, l: PackedVector2Array) -> void:
	# in Feldern von einem Meter, damit die Fläche dem Gelände folgt
	var hof := Rect2(l[0], Vector2.ZERO)
	for p in l:
		hof = hof.expand(p)
	for i in int(hof.size.x) + 1:
		for j in int(hof.size.y) + 1:
			var o := hof.position + Vector2(i, j)
			for stueck: PackedVector2Array in Geometry2D.intersect_polygons(PackedVector2Array([o, o + Vector2(1, 0), o + Vector2(1, 1), o + Vector2(0, 1)]), l):
				var ecken := Geometry2D.triangulate_polygon(stueck)
				for k in range(0, ecken.size(), 3):
					var a := stueck[ecken[k]]
					var b := stueck[ecken[k + 1]]
					var c := stueck[ecken[k + 2]]
					for p: Vector2 in ([a, b, c] if (b - a).cross(c - a) > 0.0 else [a, c, b]):
						erde.set_normal(Vector3.UP)
						erde.set_uv2(Vector2(4.0, 2.0))
						erde.set_uv(p)
						erde.add_vertex(_boden(t, p, 0.03))


## Beetpflanze: drei gekreuzte Karten mit der Seitenansicht, darüber eine gewölbte Decke mit der Draufsicht (tools/blender/veg_beet.py).
## Ohne die Decke sähe man aus Augenhöhe zwischen den stehenden Karten auf die Erde. Einheitsgröße, UV2.x = Schicht
static func polster_netz() -> ArrayMesh:
	if _polster == null:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 3:
			var u := Vector3(cos(i * PI / 3.0), 0.0, sin(i * PI / 3.0)) * 0.5
			var n := Vector3(-u.z, 0.0, u.x).normalized()
			var p := [-u, u, u + Vector3.UP, -u + Vector3.UP]
			var t := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
			for j: int in [0, 1, 2, 0, 2, 3]:
				st.set_normal(n)
				st.set_uv(t[j])
				st.set_uv2(Vector2.ZERO)
				st.add_vertex(p[j])
		for i in 8:
			for k: Vector2 in [Vector2.ZERO, Vector2.from_angle(i * TAU / 8.0), Vector2.from_angle((i + 1) * TAU / 8.0)]:
				st.set_normal(Vector3(k.x, 1.0, k.y).normalized())
				st.set_uv(k * 0.5 + Vector2(0.5, 0.5))
				st.set_uv2(Vector2(1.0, 0.0))
				st.add_vertex(Vector3(k.x * 0.5, 0.80 - 0.34 * k.length_squared(), k.y * 0.5))
		_polster = st.commit()
		Ladetakt.menge(Ladetakt.NETZ * 2)
	return _polster


static func polster_stoff() -> ShaderMaterial:
	if _polsterstoff == null:
		_polsterstoff = ShaderMaterial.new()
		_polsterstoff.shader = load("res://shaders/veg_card.gdshader")
		_polsterstoff.set_shader_parameter("grass_col", TreeModels.tex("veg_beet_col"))
		_polsterstoff.set_shader_parameter("getrennt", 1.0)
	return _polsterstoff


## schicht: BEETPFLANZE oder eine Schicht des Grasatlas (Ziergräser)
static func _pflanze(blumen: Array, t: Terrain, p: Vector2, r: float, r2: float, schicht: float, farbe: float, gross: Vector2, y := INF) -> void:
	var o := _boden(t, p, 0.02) if y == INF else Vector3(p.x, y - 0.01, p.y)
	blumen[0].append(Transform3D(Basis(Vector3.UP, r * TAU).scaled(Vector3(gross.x, gross.y, gross.x)), o))
	blumen[1].append(Color(schicht, r2, farbe, 0.0))


static func _pflanzen(lod: GartenLod, blumen: Array, sicht: float) -> void:
	if blumen[0].is_empty():
		return
	if _netz == null:
		_netz = Allotments._cross()
		_karte = ShaderMaterial.new()
		_karte.shader = load("res://shaders/veg_card.gdshader")
		_karte.set_shader_parameter("grass_col", TreeModels.tex("veg_grass_col"))
	var gras := [[], []]
	var polster := [[], []]
	for i in blumen[1].size():
		var c: Color = blumen[1][i]
		var ziel: Array = polster if c.r == BEETPFLANZE else gras
		ziel[0].append(blumen[0][i])
		# w: der Shader lässt jede Pflanze auf den letzten Metern schrumpfen
		ziel[1].append(Color(0.0 if c.r == BEETPFLANZE else c.r, c.g, c.b, sicht))
	if not gras[0].is_empty():
		lod.karten("ziergras", gras[0], gras[1], _netz, _karte, sicht)
	if not polster[0].is_empty():
		lod.karten("beetpflanze", polster[0], polster[1], polster_netz(), polster_stoff(), sicht)


static func _erde(lod: GartenLod, t: Terrain, erde: SurfaceTool) -> void:
	var netz := erde.commit()
	Ladetakt.menge(Ladetakt.NETZ * 2)
	if netz == null or netz.get_surface_count() == 0:
		return
	if _erdstoff == null:
		_erdstoff = ShaderMaterial.new()
		_erdstoff.shader = load("res://shaders/garden.gdshader")
		_erdstoff.set_shader_parameter("noise_tex", t.material.get_shader_parameter("noise_tex"))
	lod.einzeln(netz, _erdstoff, 300.0)
