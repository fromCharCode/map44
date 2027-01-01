class_name SportFeld
extends RefCounted
## Fußballplätze und Bolzplätze: Belag mit Linien, Tore mit Netz, Ballfang, Barriere, Spielerbänke und Flutlicht.
##
## Belag, Farbe, freie Ränder und Masten stehen in assets/sport/plaetze.json (tools/sportplaetze.py: Belag aus OpenStreetMap, wo er dort fehlt aus dem
## Luftbild, Masten nur wo die Karte sie zeigt). Was dort nicht steht, bleibt schlicht.

const DATEI := "res://assets/sport/plaetze.json"
const RASEN := 0
const KUNSTRASEN := 1
const WEISS := Color(0.86, 0.86, 0.85)
const ALU := Color(0.66, 0.67, 0.68)
const GRUEN := Color(0.10, 0.20, 0.13)

# Linienarten wie in sport_platz.gdshader
const OHNE := 0
const GROSSFELD := 1
const KLEINFELD := 2
const RUNDBAHN := 3
const KORBBALL := 4
const AUSSEN := 5
const HANDBALL := 6
# Freilichtbühnen und Ränge, die im Gelände liegen: Mitte des Bogens, Radien, Winkel (Grad, 0 = Ost, 90 = Süd), Gänge (Grad), Farbe.
# Nach dem städtischen Luftbild; die Stufen selbst stecken im Höhenmodell
const BOEGEN := [
	{"bei": Vector2(2800.6, 2079.9), "mitte": Vector2(2810.6, 2062.0), "radius": [20.0, 44.0], "winkel": [50.0, 203.0], "gaenge": [75.0, 103.0, 131.0, 165.0], "farbe": Color(0.34, 0.27, 0.20)},
	{"bei": Vector2(2312.4, 1594.0), "mitte": Vector2(2314.7, 1598.5), "radius": [8.0, 15.0], "winkel": [112.0, 316.0], "gaenge": [266.0], "farbe": Color(0.52, 0.49, 0.43)},
	{"bei": Vector2(1011.9, -607.7), "mitte": Vector2(1011.5, -497.6), "radius": [105.6, 120.0], "winkel": [251.4, 288.6], "gaenge": [261.9, 278.1], "farbe": Color(0.55, 0.50, 0.42)},
]

# Bahnen, die die Karte als Platz führt, nach dem Luftbild: Breite (m), Farbe. Eisschnelllaufbahn im Sommerzustand ohne Eis: heller Beton,
# außen Schutzpolster, innen das asphaltierte Trainingsfeld (Mitte, Winkel, halbe Maße) und der Bogen, der den Nordkreis schließt
const EISBAHN := Vector2(-447.1, -1266.6)
const ASPHALTOVAL := Vector2(-371.9, -1383.2)
# Laufbahnen nach dem Luftbild: Mitte, Belag (wie oben, -1 = dort ist keine), Breite (m), rote Kurvensegmente (1 = längs +, -1 = längs -)
const LAUFBAHNEN := [
	[-6555, 200, -1, 0.0, []], [-6278, -4287, 4, 4.88, []], [-2616, -542, 3, 2.5, []], [-2118, -4489, 3, 5.0, []], [-1257, -5517, 3, 5.5, []],
	[-324, -1453, 4, 9.76, [1, -1]], [-317, -2318, 2, 6.5, []], [-803, -3508, 2, 6.0, []], [1523, 2260, 4, 7.32, [1]], [2665, 27, 4, 2.44, []],
	[4988, 2031, 2, 7.0, []], [3130, -2680, 4, 6.1, [-1]], [3773, -9258, 5, 2.5, []], [5368, 3153, 4, 9.76, [1, -1]], [8231, -1570, 2, 4.0, []],
	[10518, -1604, 4, 7.32, [1, -1]],
]
const TARTAN := Color(0.58, 0.31, 0.26)
const BETON := Color(0.76, 0.74, 0.71)
const ASPHALT := Color(0.36, 0.37, 0.38)

static var _plaetze := {}            # "x_z" (Meter, gerundet) -> [Belag, Farbe, [frei längs +, längs -, quer +, quer - (m)], Flutlicht]
static var _masten := {}             # "x_z" des Platzes -> Array[[x, z, Höhe, zum Platz x, z]]
static var _geladen := false
static var _schloss := Mutex.new()
static var _mats := {}


static func laden() -> void:
	_schloss.lock()
	if not _geladen:
		_geladen = true
		if FileAccess.file_exists(DATEI):
			var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(DATEI))
			if d is Dictionary:
				for p: Array in (d as Dictionary)["plaetze"]:
					_plaetze["%d_%d" % [roundi(p[0]), roundi(p[1])]] = p.slice(2)
				for m: Array in (d as Dictionary)["masten"]:
					var k := "%d_%d" % [roundi(m[3]), roundi(m[4])]
					if not _masten.has(k):
						_masten[k] = []
					(_masten[k] as Array).append(m)
	_schloss.unlock()


static func werkstoff(k: String, t: Terrain) -> Material:
	_schloss.lock()
	if not _mats.has(k):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/sport_%s.gdshader" % k)
		if k == "platz":
			for p: String in ["albedo_arr", "rh_arr", "noise_tex"]:          # Naturrasen nimmt die Rasenschicht des Geländes
				m.set_shader_parameter(p, t.material.get_shader_parameter(p))
		_mats[k] = m
	_schloss.unlock()
	return _mats[k]


static func eintrag(c: Vector3, aus: Dictionary) -> Array:
	# Rundung: Der Schlüssel der Datei kann einen Meter neben dem gerundeten Kachelwert liegen
	for dx: int in [0, -1, 1]:
		for dz: int in [0, -1, 1]:
			var k := "%d_%d" % [roundi(c.x) + dx, roundi(c.z) + dz]
			if aus.has(k):
				return aus[k]
	return []


static func fussball(s: Sports, c: Vector3, ux: Vector3, uz: Vector3, L: float, W: float) -> void:
	laden()
	var e := eintrag(c, _plaetze)
	var belag := int(e[0]) if not e.is_empty() else RASEN
	_masten_am(s, c)
	if belag < 0:
		return                                       # im Luftbild liegt dort kein Platz
	var farbe := Color.html(String(e[1])) if not e.is_empty() else Color(0.3, 0.3, 0.3)
	var frei: Array = e[2] if not e.is_empty() else [0.0, 0.0, 0.0, 0.0]
	var licht := bool(e[3]) if not e.is_empty() else false
	var gross := L > 85.0 and W > 44.0
	# Kreide lohnt nur auf gepflegten Plätzen: Bolzplätze auf Wiesen haben keine Linien
	var linien := GROSSFELD if gross else (KLEINFELD if belag != RASEN and L > 24.0 else OHNE)
	if (belag == 2 or belag == 3) and not gross:
		linien = OHNE
	if belag == 4 and L > 34.0 and L < 50.0 and W > 15.0:
		linien = HANDBALL                            # so zeigt das Luftbild die roten Kunststoffplätze dieser Größe
	var m := 1.5 if L > 108.0 else 0.6               # die Fläche der Karte reicht oft etwas über die Linien hinaus
	var hl := L * 0.5 - m
	var hw := W * 0.5 - m
	flaeche(s, c, ux, uz, hl, hw, belag, farbe, linien, frei)
	if gross:
		s.grossfelder.append([c, hl + 3.4])
	for sg: float in [-1.0, 1.0]:
		var gl := c + ux * hl * sg
		gl.y = s.hoehe_feld(gl)
		if gross:
			tor(s, gl, ux * sg, uz, 3.66, 2.44, true)
		elif L > 50.0:
			tor(s, gl, ux * sg, uz, 2.5, 2.0, true)
		elif L > 14.0 and W > 7.0:
			tor(s, gl, ux * sg, uz, 1.5, 2.0, belag == KUNSTRASEN)
		# Ballfang hinter dem Tor, wo Platz dafür ist
		var platz := float(frei[0 if sg > 0.0 else 1])
		if L > 30.0 and platz > 2.6 and (gross or belag != RASEN):
			var b := gl + ux * sg * minf(platz - 0.6, 5.0 if gross else 2.2)
			ballfang(s, b, uz, minf(hw, 20.0 if gross else 12.0), 5.0 if gross else 4.0)
	if gross and licht:
		barriere(s, c, ux, uz, hl, hw, frei)
	if gross:
		var seite := 1.0 if float(frei[2]) >= float(frei[3]) else -1.0
		if maxf(frei[2], frei[3]) > 4.2:
			for sg: float in [-1.0, 1.0]:
				bank(s, c + uz * seite * (hw + 2.0) + ux * sg * 8.0, ux, -uz * seite)


static func _masten_am(s: Sports, c: Vector3) -> void:
	for p: Array in eintrag(c, _masten):
		mast(s, Vector3(p[0], 0.0, p[1]), float(p[2]), c - Vector3(p[0], 0.0, p[1]))


static func hartplatz(s: Sports, code: int, c: Vector3, ux: Vector3, uz: Vector3, L: float, W: float) -> void:
	## Basketball (3) und Mehrzweckplatz (4)
	laden()
	var e := eintrag(c, _plaetze)
	var belag := int(e[0]) if not e.is_empty() else 5
	_masten_am(s, c)
	var farbe := Color.html(String(e[1])) if not e.is_empty() else Color(0.55, 0.55, 0.54)
	var ort := Vector2(c.x, c.z)
	if ort.distance_to(EISBAHN) < 2.0:
		eisbahn(s, c, ux, uz, L, W)
		return
	if ort.distance_to(ASPHALTOVAL) < 2.0:
		rundbahn(s, c, ux, uz, L, W, 7.5, 5, ASPHALT)
		return
	if belag < 0:
		return                                       # im Luftbild liegt dort kein Platz
	var linien := OHNE if L < 7.0 or W < 5.0 or belag == RASEN or belag == 6 else (KORBBALL if code == 3 else AUSSEN)
	flaeche(s, c, ux, uz, L * 0.5, W * 0.5, belag, farbe, linien, [0.0, 0.0, 0.0, 0.0])
	if code != 3 or L < 7.0 or W < 5.0:
		return
	for sg: float in [-1.0, 1.0]:
		korb(s, c + ux * (L * 0.5 - 0.1) * sg, -ux * sg, uz)
	if L > 18.0:
		s._fence(c, ux, uz, L * 0.5 + 0.2, W * 0.5 + 0.2, 3.0)


static func korb(s: Sports, p: Vector3, vor: Vector3, quer: Vector3) -> void:
	## Basketballkorb: Mast mit Ausleger, Brett 1,8 x 1,05 m, Ring in 3,05 m Höhe. vor = ins Feld
	p.y = s.hoehe_feld(p)
	var u := Vector3.UP
	var stahl := Color(0.36, 0.38, 0.40)
	rohr(s, p - u * 0.1, p + u * 3.1, 0.07, stahl, 8)
	rohr(s, p + u * 2.7, p + vor * 1.1 + u * 3.3, 0.045, stahl, 6)
	rohr(s, p + u * 3.1, p + vor * 1.1 + u * 3.6, 0.045, stahl, 6)
	s.sperre(p - quer * 0.07, p + quer * 0.07, 3.0)
	s._box(p + vor * 1.15 + u * 2.9, vor, quer, 0.02, 0.9, 1.05, Color(0.84, 0.84, 0.83))
	for q: Array in [[0.0, 3.05, 0.295, 0.025], [0.0, 3.475, 0.295, 0.025], [-0.27, 3.05, 0.025, 0.45], [0.27, 3.05, 0.025, 0.45]]:
		s._box(p + vor * 1.172 + quer * float(q[0]) + u * float(q[1]), vor, quer, 0.003, q[2], q[3], Color(0.62, 0.10, 0.06))
	var m := p + vor * (1.17 + 0.15 + 0.23) + u * 3.05
	var unten := m - u * 0.42
	for i in 10:
		var a := vor * cos(TAU * i / 10.0) + quer * sin(TAU * i / 10.0)
		var b := vor * cos(TAU * (i + 1) / 10.0) + quer * sin(TAU * (i + 1) / 10.0)
		rohr(s, m + a * 0.23, m + b * 0.23, 0.01, Color(0.72, 0.20, 0.05), 4)
		gitter(s, unten + a * 0.13, unten + b * 0.13, m + b * 0.23, m + a * 0.23, 2, WEISS)


static func eisbahn(s: Sports, c: Vector3, ux: Vector3, uz: Vector3, L: float, W: float) -> void:
	var rand := rundbahn(s, c, ux, uz, L, W, 14.0, 5, BETON)
	var up := Vector3.UP
	# Schutzpolster außen, 1,1 m hoch, in Feldern blau und weiß. An der Westseite bleiben die Zugänge von den Kabinen offen
	for i in rand.size():
		var a := rand[i]
		var b := rand[(i + 1) % rand.size()]
		var m := (a + b) * 0.5
		if absf(m.x + 479.5) < 5.0 and absf(m.z + 1284.0) < 6.0:
			continue
		var l := Vector3(b.x - a.x, 0.0, b.z - a.z)
		var halb := l.length() * 0.5
		l = l.normalized()
		s._box(Vector3(m.x, minf(a.y, b.y) - 0.05, m.z), l, Vector3(-l.z, 0.0, l.x), halb + 0.05, 0.16, 1.15, Color(0.13, 0.36, 0.66) if i % 5 < 3 else Color(0.80, 0.81, 0.82), true)
	flaeche(s, Vector3(-457.4, 0.0, -1247.2), Vector3(-0.599, 0.0, 0.801), Vector3(-0.801, 0.0, -0.599), 22.2, 16.5, 5, ASPHALT, OHNE, [0.0, 0.0, 0.0, 0.0])
	var mitte := Vector3(-428.0, 0.0, -1301.6)
	var st := s.feld_st()
	for i in 14:
		var w := [deg_to_rad(28.0 + 180.0 * i / 14.0), deg_to_rad(28.0 + 180.0 * (i + 1) / 14.0)]
		var p: Array = []
		var uv: Array = []
		for q: Array in [[0, 19.0], [0, 25.5], [1, 25.5], [1, 19.0]]:
			var v := mitte + Vector3(cos(float(w[q[0]])), 0.0, sin(float(w[q[0]]))) * float(q[1])
			v.y = s.terrain.height_at(v.x, v.z) + 0.05
			p.append(v)
			uv.append(Vector2(v.x, v.z))
		_viereck(s, st, p, uv, Color(BETON.r, BETON.g, BETON.b, 5.0 / 63.0), Vector2.ZERO)


static func rundbahn(s: Sports, c: Vector3, ux: Vector3, uz: Vector3, L: float, W: float, breit: float, belag: int, farbe: Color) -> PackedVector3Array:
	## Ring aus zwei Geraden und zwei Halbkreisen, Kunststoff mit Bahnlinien. Er folgt dem Gelände geglättet, damit er neben
	## dem Platz nicht schwebt. Zurück kommt der Außenrand
	var bahnen := roundi(breit / 1.22)
	var art := RUNDBAHN if belag == 4 else OHNE
	var ra := W * 0.5
	var halb := maxf(L - W, 10.0) * 0.5
	var mitten: Array = []                          # [Mittelpunkt des Radius, Richtung nach außen]
	var ger := maxi(2, ceili(halb * 2.0 / 5.0))
	for sg: float in [1.0, -1.0]:
		for i in 21:
			var w := -PI * 0.5 + PI * i / 20.0
			mitten.append([c + ux * halb * sg, (ux * cos(w) + uz * sin(w)) * sg])
		for i in range(1, ger):
			mitten.append([c + ux * halb * sg * (1.0 - 2.0 * float(i) / ger), uz * sg])
	var n := mitten.size()
	var quer := [0.0, breit * 0.5, breit]
	var boden: Array[PackedFloat32Array] = []
	for j in 3:
		var h := PackedFloat32Array()
		for i in n:
			var p: Vector3 = mitten[i][0] + (mitten[i][1] as Vector3) * (ra - breit + float(quer[j]))
			var g := s.terrain.height_at(p.x, p.z)
			for d: Vector3 in [Vector3(1.5, 0, 0), Vector3(-1.5, 0, 0), Vector3(0, 0, 1.5), Vector3(0, 0, -1.5)]:
				g = maxf(g, s.terrain.height_at(p.x + d.x, p.z + d.z))
			h.append(g)
		boden.append(h)
	var ring: Array[PackedVector3Array] = []
	for j in 3:
		var q := PackedVector3Array()
		for i in n:
			var p: Vector3 = mitten[i][0] + (mitten[i][1] as Vector3) * (ra - breit + float(quer[j]))
			var glatt := 0.0
			for d in range(-2, 3):
				glatt += boden[j][posmod(i + d, n)] * 0.2
			p.y = maxf(glatt, boden[j][i]) + 0.05
			q.append(p)
		ring.append(q)
	var st := s.feld_st()
	var ton := Color(farbe.r, farbe.g, farbe.b, (belag + 8 * art) / 63.0)
	var halbe := Vector2(bahnen, 0.0)
	var lauf := 0.0
	for i in n:
		var k := (i + 1) % n
		var weit := ring[1][i].distance_to(ring[1][k])
		for j in 2:
			_viereck(s, st, [ring[j][i], ring[j + 1][i], ring[j + 1][k], ring[j][k]],
				[Vector2(lauf, quer[j]), Vector2(lauf, quer[j + 1]), Vector2(lauf + weit, quer[j + 1]), Vector2(lauf + weit, quer[j])], ton, halbe)
		for j: int in [0, 2]:                        # Kante 30 cm bis unter den Boden
			var aus: Array[Vector3] = []
			for f: int in [i, k]:
				var p := ring[j][f] + (mitten[f][1] as Vector3) * (0.3 if j == 2 else -0.3)
				p.y = minf(ring[j][f].y, s.terrain.height_at(p.x, p.z)) - 0.06
				aus.append(p)
			var v := -0.3 if j == 0 else breit + 0.3
			_viereck(s, st, [ring[j][i], aus[0], aus[1], ring[j][k]], [Vector2(lauf, quer[j]), Vector2(lauf, v), Vector2(lauf + weit, v), Vector2(lauf + weit, quer[j])],
				Color(0.47, 0.46, 0.44, 5.0 / 63.0), Vector2.ZERO)
		lauf += weit
	s.innenrand = ring[0]
	return ring[2]


static func laufbahn(s: Sports, c: Vector3, ux: Vector3, uz: Vector3, L: float, W: float) -> void:
	var b: Array = [0, 0, 4, (6 if W < 80.0 else 8) * 1.22, []]
	for q: Array in LAUFBAHNEN:
		if Vector2(q[0], q[1]).distance_to(Vector2(c.x, c.z)) < 3.0:
			b = q
	if int(b[2]) < 0:
		return
	rundbahn(s, c, ux, uz, L, W, float(b[3]), int(b[2]), TARTAN if int(b[2]) == 4 else ASPHALT)
	# Kurvensegmente zwischen Platz und Bahn in Streifen längs der Bahn
	var ab := maxf(L - W, 10.0) * 0.5
	for g: Array in s.grossfelder:
		if (g[0] as Vector3).distance_to(Vector3(c.x, (g[0] as Vector3).y, c.z)) < 15.0:
			ab = float(g[1])
	var rand: PackedVector3Array = s.innenrand
	var st := s.feld_st()
	var ton := Color(TARTAN.r, TARTAN.g, TARTAN.b, 4.0 / 63.0)
	for sg: float in b[4]:
		var o := 0 if sg > 0.0 else rand.size() / 2
		for i in 20:
			var p := rand[o + i] - c
			var q := rand[o + i + 1] - c
			var e := [Vector2(p.dot(ux) * sg, p.dot(uz)), Vector2(q.dot(ux) * sg, q.dot(uz))]
			var weit: float = maxf(e[0].x, e[1].x) - ab
			if weit < 0.05:
				continue
			var n := ceili(weit / 5.0)
			for k in n:
				var ecken: Array = []
				var uv: Array = []
				for f: Array in [[0, k], [1, k], [1, k + 1], [0, k + 1]]:
					var v: Vector2 = e[f[0]]
					v.x = lerpf(minf(ab, v.x), v.x, float(f[1]) / n)
					var m := c + ux * v.x * sg + uz * v.y
					m.y = s.terrain.height_at(m.x, m.z)
					for d: Vector3 in [ux, -ux, uz, -uz]:
						m.y = maxf(m.y, s.terrain.height_at(m.x + d.x * 1.5, m.z + d.z * 1.5))
					m.y += 0.04
					ecken.append(m)
					uv.append(Vector2(v.x * sg, v.y))
				_viereck(s, st, ecken, uv, ton, Vector2.ZERO)


static func an_laufbahn(c: Vector3) -> bool:
	## Liegt der Punkt in einer der Anlagen, deren Segmente laufbahn() selbst baut?
	return LAUFBAHNEN.any(func(q: Array) -> bool: return Vector2(q[0], q[1]).distance_to(Vector2(c.x, c.z)) < 72.0)


static func sitzstufen(s: Sports, c: Vector3, ux: Vector3, uz: Vector3, L: float, D: float) -> void:
	## Sitzreihen im Gelände: Die Stufen liegen auf dem Boden, wie ihn das Höhenmodell zeigt. Ein Block aus Stufen stünde davor wie ein Haus
	var stein := Color(0.50, 0.48, 0.44)
	for b: Dictionary in BOEGEN:
		if (b["bei"] as Vector2).distance_to(Vector2(c.x, c.z)) > 3.0:
			continue
		var mitte: Vector2 = b["mitte"]
		var r := float(b["radius"][0])
		while r <= float(b["radius"][1]):
			var stufe := 2.4 / r
			var w := deg_to_rad(b["winkel"][0])
			while w < deg_to_rad(b["winkel"][1]) - stufe * 0.5:
				var am_gang := (b["gaenge"] as Array).any(func(g: float) -> bool: return absf(deg_to_rad(g) - w - stufe * 0.5) * r < 1.4)
				if not am_gang:
					var d := Vector3(cos(w + stufe * 0.5), 0.0, sin(w + stufe * 0.5))
					_sitz(s, Vector3(mitte.x, 0.0, mitte.y) + d * r, Vector3(-d.z, 0.0, d.x), d, 1.2, b["farbe"])
				w += stufe
			r += 0.95
		return
	var reihen := clampi(roundi(D / 0.9), 2, 12)
	var n := maxi(1, roundi(L / 3.0))
	for k in reihen:
		for i in n:
			_sitz(s, c + ux * ((i + 0.5) / n - 0.5) * L + uz * ((k + 0.5) / reihen - 0.5) * D, ux, uz, L / n * 0.5, stein)


static func _sitz(s: Sports, p: Vector3, laengs: Vector3, tief: Vector3, halb: float, farbe: Color) -> void:
	var h := INF
	var o := -INF
	for x: float in [-halb, halb]:
		var g := s.terrain.height_at(p.x + laengs.x * x, p.z + laengs.z * x)
		h = minf(h, g)
		o = maxf(o, g)
	s._box(Vector3(p.x, h - 0.1, p.z), laengs, tief, halb, 0.2, o - h + 0.52, farbe, true)


static func flaeche(s: Sports, c: Vector3, ux: Vector3, uz: Vector3, hl: float, hw: float, belag: int, farbe: Color, linien: int, frei: Array) -> void:
	## Platz als Ebene durch das Gelände, dem Boden folgt er nur, wo der daraus hervorsteht. Der Rand läuft auf die Wiese aus
	var aus: Array[float] = []                    # befestigter Rand je Seite (+x, -x, +z, -z)
	var voll := 3.0 if hl > 40.0 else 1.0
	for i in 4:
		aus.append(clampf(float(frei[i]) - 1.0, 0.25, voll))
	var x0 := -hl - aus[1]
	var x1 := hl + aus[0]
	var z0 := -hw - aus[3]
	var z1 := hw + aus[2]
	var nx := maxi(2, ceili((x1 - x0) / 4.0))
	var nz := maxi(2, ceili((z1 - z0) / 4.0))
	var t := s.terrain
	var reihe := nx + 1
	var boden := PackedFloat32Array()
	var px := (x1 - x0) / nx
	var pz := (z1 - z0) / nz
	for k in nz + 1:
		for i in reihe:
			var p := c + ux * (x0 + px * i) + uz * (z0 + pz * k)
			var h := t.height_at(p.x, p.z)
			for o: Vector3 in [ux * px * 0.5, uz * pz * 0.5, (ux * px + uz * pz) * 0.5]:
				h = maxf(h, maxf(t.height_at(p.x + o.x, p.z + o.z), t.height_at(p.x - o.x, p.z - o.z)))
			boden.append(h)
	# Ausgleichsebene (kleinste Quadrate im regelmäßigen Raster)
	var mw := 0.0
	var sx := 0.0
	var sz := 0.0
	var gx := 0.0
	var gz := 0.0
	for k in nz + 1:
		for i in reihe:
			var h := boden[k * reihe + i]
			var a := i - nx * 0.5
			var b := k - nz * 0.5
			mw += h
			sx += h * a
			sz += h * b
			gx += a * a
			gz += b * b
	mw /= boden.size()
	sx /= maxf(gx, 1.0)
	sz /= maxf(gz, 1.0)
	var rest := PackedFloat32Array()
	for k in nz + 1:
		for i in reihe:
			rest.append(boden[k * reihe + i] - mw - sx * (i - nx * 0.5) - sz * (k - nz * 0.5))
	var sortiert := rest.duplicate()
	sortiert.sort()
	var mitte := sortiert[sortiert.size() / 2]
	var hub := mitte
	for r in rest:
		if r < mitte + 0.12:
			hub = maxf(hub, r)
	hub += 0.045
	var at := PackedVector3Array()
	for k in nz + 1:
		for i in reihe:
			var p := c + ux * (x0 + px * i) + uz * (z0 + pz * k)
			p.y = maxf(mw + sx * (i - nx * 0.5) + sz * (k - nz * 0.5) + hub, boden[k * reihe + i] + 0.03)
			at.append(p)
	s.merke_feld(c, ux, uz, Vector4(x0, z0, px, pz), nx, nz, at)
	var st := s.feld_st()
	var col := Color(farbe.r, farbe.g, farbe.b, (belag + 8 * linien) / 63.0)
	var ecke := func(i: int, k: int) -> Vector2: return Vector2(x0 + px * i, z0 + pz * k)
	for k in nz:
		for i in nx:
			var o := k * reihe + i
			_viereck(s, st, [at[o], at[o + reihe], at[o + reihe + 1], at[o + 1]], [ecke.call(i, k), ecke.call(i, k + 1), ecke.call(i + 1, k + 1), ecke.call(i + 1, k)], col, Vector2(hl, hw))
	# Auslauf 1 m bis unter den Boden: bei Rasen mit Gras, sonst mit einem Streifen aus Platten
	var rand_col := Color(0.47, 0.46, 0.44, 5.0 / 63.0) if belag != RASEN else Color(farbe.r, farbe.g, farbe.b, 0.0)
	var breit := 1.0 if belag == RASEN else 0.45
	var umlauf: Array = []
	for i in nx:
		umlauf.append([i, 0, i + 1, 0, -uz])
		umlauf.append([nx - i, nz, nx - i - 1, nz, uz])
	for k in nz:
		umlauf.append([nx, k, nx, k + 1, ux])
		umlauf.append([0, nz - k, 0, nz - k - 1, -ux])
	for u: Array in umlauf:
		var a := at[int(u[1]) * reihe + int(u[0])]
		var b := at[int(u[3]) * reihe + int(u[2])]
		var n: Vector3 = u[4]
		var a2 := a + n * breit
		var b2 := b + n * breit
		a2.y = minf(a.y, t.height_at(a2.x, a2.z)) - 0.08
		b2.y = minf(b.y, t.height_at(b2.x, b2.z)) - 0.08
		var ua: Vector2 = ecke.call(u[0], u[1])
		var ub: Vector2 = ecke.call(u[2], u[3])
		var nn := Vector2(n.dot(ux), n.dot(uz)) * breit
		_viereck(s, st, [b, a, a2, b2], [ub, ua, ua + nn, ub + nn], rand_col, Vector2(hl, hw))


static func _viereck(s: Sports, st: SurfaceTool, p: Array, uv: Array, col: Color, halb: Vector2) -> void:
	var n := ((p[1] as Vector3) - (p[0] as Vector3)).cross((p[2] as Vector3) - (p[0] as Vector3)).normalized()
	var folge := [0, 2, 1, 0, 3, 2]
	if n.y < 0.0:
		n = -n
		folge = [0, 1, 2, 0, 2, 3]
	for i: int in folge:
		st.set_normal(n)
		st.set_color(col)
		st.set_uv(uv[i])
		st.set_uv2(halb)
		st.add_vertex(p[i])
		s.fest(p[i])


static func gitter(s: Sports, a: Vector3, b: Vector3, c: Vector3, d: Vector3, art: int, farbe: Color) -> void:
	## Viereck a-b unten, c-d oben (d über a)
	var st := s.gitter_st()
	var n := (b - a).cross(d - a).normalized()
	var l := a.distance_to(b)
	var h := a.distance_to(d)
	var uv := [Vector2(0, 0), Vector2(l, 0), Vector2(c.distance_to(d), h), Vector2(0, h)]
	var p := [a, b, c, d]
	for i: int in [0, 2, 1, 0, 3, 2]:
		st.set_normal(n)
		st.set_color(Color(farbe.r, farbe.g, farbe.b, art / 7.0))
		st.set_uv(uv[i])
		st.add_vertex(p[i])


static func rohr(s: Sports, a: Vector3, b: Vector3, r: float, farbe: Color, n := 6, r2 := -1.0) -> void:
	var d := (b - a).normalized()
	var q := d.cross(Vector3.RIGHT if absf(d.y) > 0.9 else Vector3.UP).normalized()
	var o := q.cross(d)
	var e := r if r2 < 0.0 else r2
	for i in n:
		var w0 := TAU * i / n
		var w1 := TAU * (i + 1) / n
		var v0 := q * cos(w0) + o * sin(w0)
		var v1 := q * cos(w1) + o * sin(w1)
		s._quad_w(s._st, a + v0 * r, a + v1 * r, b + v1 * e, b + v0 * e, farbe, v0 + v1)


static func tor(s: Sports, gl: Vector3, hinten: Vector3, quer: Vector3, halb: float, hoch: float, netz: bool) -> void:
	## Tor nach Regelmaß: Pfosten und Latte 12 cm rund, Netz auf zwei Bügeln. gl = Mitte der Torlinie, hinten = vom Feld weg
	var r := 0.06 if halb > 2.0 else 0.045
	var up := Vector3.UP
	var vorn := gl + hinten * r
	for sg: float in [-1.0, 1.0]:
		var p := vorn + quer * sg * (halb + r)
		rohr(s, p - up * 0.1, p + up * (hoch + r), r, WEISS, 8)
		s.sperre(p - quer * r, p + quer * r, hoch)
	rohr(s, vorn - quer * (halb + 2.0 * r) + up * (hoch + r), vorn + quer * (halb + 2.0 * r) + up * (hoch + r), r, WEISS, 8)
	if not netz:
		return
	var oben := 0.9 if halb > 2.0 else 0.6
	var tief := 2.0 if halb > 3.0 else (1.4 if halb > 2.0 else 1.0)
	var ecken: Array[Vector3] = []
	for sg: float in [-1.0, 1.0]:
		var p := vorn + quer * sg * (halb + r)
		var a := p + up * hoch
		var b := p + up * (hoch - 0.05) + hinten * oben
		var c := p + up * 0.04 + hinten * tief
		rohr(s, a, b, 0.018, ALU, 5)
		rohr(s, b, c, 0.018, ALU, 5)
		rohr(s, p + up * 0.04, c, 0.02, ALU, 5)
		ecken.append_array([p + up * 0.02, a, b, c])
		var e: Array[Vector3] = [p + up * 0.02, c, b, a]
		gitter(s, e[0], e[1], e[2], e[3], 2, WEISS)
	rohr(s, ecken[3], ecken[7], 0.02, ALU, 5)
	gitter(s, ecken[3], ecken[7], ecken[6], ecken[2], 2, WEISS)
	gitter(s, ecken[2], ecken[6], ecken[5], ecken[1], 2, WEISS)
	s.sperre(ecken[3], ecken[7], hoch)


static func ballfang(s: Sports, mitte: Vector3, quer: Vector3, halb: float, hoch: float) -> void:
	## Unten Stabmatte 2 m, darüber Netz, Pfosten alle 4 m
	var n := maxi(1, roundi(halb * 2.0 / 4.0))
	var alt := Vector3.ZERO
	for i in n + 1:
		var p := mitte + quer * (-halb + 2.0 * halb * i / n)
		p.y = s.terrain.height_at(p.x, p.z)
		rohr(s, p - Vector3.UP * 0.2, p + Vector3.UP * hoch, 0.045, GRUEN, 6)
		if i > 0:
			var u := Vector3.UP
			gitter(s, alt + u * 0.05, p + u * 0.05, p + u * 2.03, alt + u * 2.03, 3, GRUEN)
			gitter(s, alt + u * 2.03, p + u * 2.03, p + u * hoch, alt + u * hoch, 1, GRUEN)
			rohr(s, alt + u * hoch, p + u * hoch, 0.02, GRUEN, 4)
			s.sperre(alt, p, 2.5)
		alt = p


static func barriere(s: Sports, c: Vector3, ux: Vector3, uz: Vector3, hl: float, hw: float, frei: Array) -> void:
	## Handlauf 1,1 m hoch, 3 m neben den Linien, nur an Seiten mit freiem Rand. In der Mitte der Längsseite offen für die Bänke
	for i in 4:
		if float(frei[i]) < 4.0:
			continue
		var n: Vector3 = [ux, -ux, uz, -uz][i]
		var l := uz if i < 2 else ux
		var ab := (hl if i < 2 else hw) + 3.0
		var halb := (hw if i < 2 else hl) + 3.0
		var k := maxi(2, roundi(halb * 2.0 / 2.5))
		var alt := Vector3.ZERO
		for j in k + 1:
			var w := -halb + 2.0 * halb * j / k
			var p := c + n * ab + l * w
			p.y = s.terrain.height_at(p.x, p.z)
			var offen := i >= 2 and absf(w) < 14.0
			if not offen:
				rohr(s, p - Vector3.UP * 0.1, p + Vector3.UP * 1.08, 0.03, ALU, 5)
			if j > 0 and not (i >= 2 and absf(w - halb / k) < 14.0):
				rohr(s, alt + Vector3.UP * 1.1, p + Vector3.UP * 1.1, 0.03, ALU, 5)
				s.sperre(alt, p, 1.1)
			alt = p


static func bank(s: Sports, p: Vector3, laengs: Vector3, zum_feld: Vector3) -> void:
	## Überdachte Spielerbank, 5 m, mit klaren Seiten
	p.y = s.hoehe_feld(p)
	var h := 2.5
	var u := Vector3.UP
	var rahmen := Color(0.32, 0.34, 0.36)
	for x: float in [-h, 0.0, h]:
		var q := p + laengs * x
		rohr(s, q - zum_feld * 0.75, q - zum_feld * 0.75 + u * 1.75, 0.03, rahmen, 5)
		rohr(s, q - zum_feld * 0.75 + u * 1.75, q - zum_feld * 0.1 + u * 2.1, 0.03, rahmen, 5)
		rohr(s, q - zum_feld * 0.1 + u * 2.1, q + zum_feld * 0.45 + u * 2.0, 0.03, rahmen, 5)
	s._box(p - zum_feld * 0.45 + u * 0.40, laengs, zum_feld, h - 0.1, 0.18, 0.05, Color(0.20, 0.30, 0.46))
	s._box(p - zum_feld * 0.77, laengs, zum_feld, h, 0.02, 1.75, Color(0.13, 0.16, 0.18), true)
	var a := p - zum_feld * 0.78 + u * 1.76
	var b := p - zum_feld * 0.1 + u * 2.12
	var d := p + zum_feld * 0.45 + u * 2.02
	for x: float in [-h, h]:                          # Seitenwände bis zur Sitzkante
		var q := p + laengs * x
		for sg: float in [-1.0, 1.0]:
			s._quad_w(s._st, q - zum_feld * 0.77, q - zum_feld * 0.15, q - zum_feld * 0.1 + u * 2.1, q - zum_feld * 0.77 + u * 1.75, Color(0.13, 0.16, 0.18), laengs * sg)
	for w: Array in [[a, b], [b, d]]:
		s._quad_w(s._st, w[0] - laengs * h, w[0] + laengs * h, w[1] + laengs * h, w[1] - laengs * h, Color(0.13, 0.16, 0.18), u)
		s._quad_w(s._st, w[0] - laengs * h - u * 0.02, w[0] + laengs * h - u * 0.02, w[1] + laengs * h - u * 0.02, w[1] - laengs * h - u * 0.02, Color(0.20, 0.23, 0.25), -u)


static func mast(s: Sports, p: Vector3, hoch: float, zu: Vector3) -> void:
	p.y = s.terrain.height_at(p.x, p.z)
	var v := zu.normalized() if zu.length() > 0.5 else Vector3.RIGHT
	var q := Vector3(-v.z, 0.0, v.x)
	var u := Vector3.UP
	rohr(s, p - u * 0.2, p + u * hoch, 0.14, ALU, 8, 0.06)
	s._box(p - u * 0.1, v, q, 0.3, 0.3, 0.25, Color(0.5, 0.49, 0.47))
	s.sperre(p - q * 0.14, p + q * 0.14, 3.0)
	rohr(s, p + u * hoch - q * 1.1, p + u * hoch + q * 1.1, 0.04, ALU, 5)
	for x: float in [-0.8, 0.8]:
		# Strahler 0,55 x 0,5 m, um 25 Grad nach unten geneigt
		var k := p + u * (hoch + 0.12) + q * x + v * 0.15
		var vorn := (v * cos(0.9) - u * sin(0.9)).normalized()
		var auf := q.cross(vorn).normalized()
		if auf.y < 0.0:
			auf = -auf
		var e: Array[Vector3] = [k - q * 0.28 - auf * 0.25, k + q * 0.28 - auf * 0.25, k + q * 0.28 + auf * 0.25, k - q * 0.28 + auf * 0.25]
		s._quad_w(s._st, e[0], e[1], e[2], e[3], Color(0.86, 0.87, 0.86), vorn)
		for i in 4:
			var a := e[i]
			var b := e[(i + 1) % 4]
			s._quad_w(s._st, a, b, b - vorn * 0.14, a - vorn * 0.14, Color(0.30, 0.31, 0.32), (a + b) * 0.5 - k)
		s._quad_w(s._st, e[0] - vorn * 0.14, e[1] - vorn * 0.14, e[2] - vorn * 0.14, e[3] - vorn * 0.14, Color(0.30, 0.31, 0.32), -vorn)
