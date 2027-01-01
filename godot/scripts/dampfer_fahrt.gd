class_name DampferFahrt
extends RefCounted
## Fahrverhalten eines von Hand gesteuerten Schiffs der Weißen Flotte. Gerechnet wird in der Weltebene (x Ost, z Süd als y), die
## Grenzen stehen in Flusskoordinaten (assets/models/schiffe/ufer.json, erzeugt von tools/flotte/ufer.py).
## Schub: Schlupf zwischen Schaufeln und Wasser, Widerstand mit dem Quadrat der Fahrt. Volle Fahrt 16 km/h durchs Wasser, Anfahren rund eine
## Minute, aus voller Fahrt steht das Schiff nach gut einer Schiffslänge. Das Ruder wirkt nur in Fahrt, der Wendekreis misst knapp drei Schiffslängen.
## Zusammenstöße sind reibungsfreie Schubser: Der Rumpf gleitet an Ufer, Pfeilern und anderen Schiffen ab und lässt sich immer wieder lösen.

const GRENZEN := "res://assets/models/schiffe/ufer.json"
const UMRISSE := "res://assets/models/schiffe/umriss.json"      # am Netz gemessen, tools/flotte/umriss.py
const STUFEN := ["VOLL ZURÜCK", "HALB ZURÜCK", "LANGSAM ZURÜCK", "STOPP", "LANGSAM", "HALB", "VOLL"]
const RAD := [-4.4, -3.0, -1.6, 0.0, 1.9, 3.6, 5.6]            # Geschwindigkeit der Schaufeln (m/s) je Stufe
const STOPP := 3
const RUDER_MAX := 0.70
const SCHWENK := 0.14             # so weit dreht das Schiff beim Ablegen zum Strom (Bogenmaß)
const RAND := 0.3                # Abstand, den die Rümpfe zweier Schiffe halten
const FLACH := 5.0               # so nah kommt der Rumpf dem Ufer höchstens, davor bremst flaches Wasser

static var _grenzen := {}
static var _umrisse := {}        # Schiff -> konvexe Teile [Ecken, Lot nach außen je Kante]: Rumpf, Radkasten, Beiboote

var boats: Boats
var b: Dictionary
var p := Vector2.ZERO            # Schiffsmitte
var phi := 0.0                   # Bug = (cos, sin), wächst nach Steuerbord
var u := 0.0                     # Fahrt voraus durchs Wasser
var v := 0.0                     # Abdrift nach Steuerbord
var r := 0.0                     # Drehrate
var s := 0.0
var n := 0.0
var stufe := STOPP               # Befehl am Telegrafen
var antwort := STOPP             # Rückmeldung aus der Maschine
var rad := 0.0                   # Geschwindigkeit der Schaufeln
var ruder := 0.0                 # -1 Backbord bis 1 Steuerbord, Lage des Blatts
var bogen := 0.0                 # geglättete Krümmung der Bahn, für das Kielwasser
var grund := Vector2.ZERO        # Fahrt über Grund
var stoss := 0.0                 # stärkster Anstoß seit dem letzten Abholen (m/s)
var hinweis := ""                # was gerade im Weg ist
var tiefste := 0.0               # größte Eindringtiefe des Rumpfs, für den Prüflauf
var tiefste_wo := ""             # wo das war, nur für den Prüflauf
var flach := 0.0                 # 0 tief, 1 kurz vor dem Auflaufen
var abstoss := 0.0               # so viele Meter drückt die Mannschaft das Schiff noch vom Steg oder von einem Hindernis ab
var ab_weg := Vector2.ZERO       # Richtung dabei, Weltebene
var ab_dreh := 0.0               # Drehung dabei, je Meter
var _pfeiler_t := 0.0            # davon an einer Brücke
var _duldung := {}               # Brücke -> so weit ragt das Schiff am Liegeplatz in ihren Bereich
var _duld_ort := 0.0
var _klemm := 0.0                # so lange hat das Schiff seit der letzten Kontrolle ein Hindernis berührt
var _uhr := 0.0                  # Zeit seit der letzten Kontrolle
var _stand := Vector3.ZERO       # Ort und Kurs bei der letzten Kontrolle
var _druck := Vector2.ZERO       # Summe der Richtungen, in die es dort hinausgeht
var _warte := 0.0
var _rumpf := PackedVector2Array()             # Umriss: (voraus, Steuerbord)
var _lang := 60.0
var _stege: Array = []           # Pontons als [s, Ecken, Lote, geduldete Eindringung]


func setup(bo: Boats, schiff: Dictionary, l: Dictionary) -> void:
	boats = bo
	b = schiff
	if _grenzen.is_empty():
		var g: Variant = JSON.parse_string(FileAccess.get_file_as_string(GRENZEN))
		_grenzen = g if g is Dictionary else {}
		for k: String in ["links", "rechts"]:
			_grenzen[k] = PackedFloat32Array(_grenzen[k])
	var d: Dictionary = b["d"]
	_lang = d["laenge"]
	var h := _lang * 0.5
	var hb := float(d["rumpfbreite"]) * 0.5
	_rumpf = PackedVector2Array([Vector2(h, 0.0), Vector2(-h, 0.0)])
	var t := 4.0
	while t < _lang - 2.0:
		var y := hb * clampf(minf(sqrt(t / 16.0), sqrt((_lang - t) / 7.0)), 0.3, 1.0)
		_rumpf.append_array([Vector2(h - t, y), Vector2(h - t, -y)])
		t += 6.0
	if d["rad"] != null:
		for x: float in [-5.5, 0.0, 5.5]:
			_rumpf.append_array([Vector2(h - float(d["rad"][0]) + x, float(d["breite"]) * 0.5), Vector2(h - float(d["rad"][0]) + x, -float(d["breite"]) * 0.5)])
	s = l["s"]
	n = l["n"]
	p = boats.punkt(s, n)
	var ac := boats._richtung(s)
	phi = ac.angle() + float(l["w"])
	var bug := Vector2.from_angle(phi)
	grund = ac * float(l["vs"]) + Vector2(-ac.y, ac.x) * float(l["vn"])
	var w := grund - _strom(s, n, ac) if not l["fest"] else Vector2.ZERO
	u = w.dot(bug)
	v = w.dot(Vector2(-bug.y, bug.x))
	r = l["vw"]
	rad = u * 1.25
	# ein fahrendes Schiff übernimmt man mit der Stufe, die zu seiner Fahrt passt
	stufe = STOPP
	for i in RAD.size():
		if absf(RAD[i] - rad) < absf(RAD[stufe] - rad):
			stufe = i
	antwort = stufe
	for id: String in Landings.daten():
		var a: Dictionary = Landings.daten()[id]
		if a.has("ponton"):
			var sa := boats._richtung(a["s"])
			var hin := Vector2(-sa.y, sa.x) * float(a["ufer"])
			var m := boats.punkt(a["s"], float(a["n"]) - float(a["ufer"]) * 2.85)
			var umriss := _teil(PackedVector2Array([m - sa * 6.0, m + sa * 6.0, m + sa * 6.0 + hin * 14.0, m - sa * 6.0 + hin * 14.0]))
			_stege.append([float(a["s"]), umriss[0], umriss[1], 0.0])
	if l["fest"]:
		am_steg()


## Am Liegeplatz steht der Ponton so dicht am Radkasten, dass sich die Umrisse um Zentimeter überdecken können. Das gilt dort nicht als Berührung
func am_steg() -> void:
	var bug := Vector2.from_angle(phi)
	for st: Array in _stege:
		st[3] = 0.0
		if absf(float(st[0]) - s) < 60.0:
			for t: Array in _lage_teile(b["key"], Vector2.ZERO, bug):
				var k := _naehe(t, _schieben(st, -p), 0.5)
				if not k.is_empty():
					st[3] = maxf(st[3], 0.02 - float(k[0]))
	# Die Leipzig liegt mit dem Heck schon neben der Carolabrücke. Die Brücke schöbe sie sonst längs und mit dem Radkasten in den Ponton
	_duldung = {}
	_duld_ort = s
	for br: Dictionary in _grenzen["oeffnungen"]:
		if absf(float(br["s"]) - s) < 95.0 and _daneben(br):
			var tief := float(br["lang"]) + 1.6 - (absf(float(br["s"]) - s) - _lang * 0.5)
			if tief > 0.0:
				_duldung[br["s"]] = tief


# --- Umrisse ----------------------------------------------------------------------------------------------------------

## Ecken eines konvexen Vielecks mit den Loten seiner Kanten nach außen
static func _teil(e: PackedVector2Array) -> Array:
	var mitte := Vector2.ZERO
	for q: Vector2 in e:
		mitte += q / e.size()
	var lot := PackedVector2Array()
	for i in e.size():
		var k := e[(i + 1) % e.size()] - e[i]
		var n0 := Vector2(k.y, -k.x).normalized()
		lot.append(n0 if n0.dot(e[i] - mitte) >= 0.0 else -n0)
	return [e, lot]


static func _schieben(st: Array, um: Vector2) -> Array:
	var e := PackedVector2Array()
	for q: Vector2 in st[1]:
		e.append(q + um)
	return [e, st[2]]


static func _lage_teile(key: String, ort: Vector2, bug: Vector2) -> Array:
	if _umrisse.is_empty():
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(UMRISSE))
		_umrisse = {"": []}
		for k: String in (d if d is Dictionary else {}):
			_umrisse[k] = []
			for t: Array in d[k]:
				var e := PackedVector2Array()
				for q: Array in t:
					e.append(Vector2(q[0], q[1]))
				(_umrisse[k] as Array).append(_teil(e))
	var r0: Array = []
	var x := Transform2D(bug, Vector2(-bug.y, bug.x), ort)
	var dreh := Transform2D(bug, Vector2(-bug.y, bug.x), Vector2.ZERO)
	for t: Array in _umrisse.get(key, []):
		r0.append([x * (t[0] as PackedVector2Array), dreh * (t[1] as PackedVector2Array)])
	return r0


## Abstand zweier konvexer Vielecke: [Abstand (negativ = so tief stecken sie ineinander), Richtung, in die a hinausmuss, Berührpunkt],
## leer, wenn sie weiter als rand auseinanderliegen. Gesucht wird die Kante mit dem kürzesten Weg hinaus: So beginnt jede Berührung bei null,
## auch wenn sich zwei Schiffsspitzen treffen, und es gibt keinen Sprung in die Tiefe.
static func _naehe(a: Array, c: Array, rand: float) -> Array:
	var best := -INF
	var hin := Vector2.ZERO
	var wo := Vector2.ZERO
	for seite in 2:
		var e: PackedVector2Array = (c if seite == 0 else a)[0]
		var lot: PackedVector2Array = (c if seite == 0 else a)[1]
		var o: PackedVector2Array = (a if seite == 0 else c)[0]
		for i in e.size():
			var l := lot[i]
			var ab := e[i].dot(l)
			var tief := INF
			for q: Vector2 in o:
				tief = minf(tief, q.dot(l))
			if tief - ab > rand:
				return []
			if tief - ab > best:
				best = tief - ab
				hin = l if seite == 0 else -l
				# liegen zwei Kanten aneinander, ist die Mitte der Punkt, sonst drehte jeder Schub das Schiff hin und her
				var summe := Vector2.ZERO
				var zahl := 0
				for q: Vector2 in o:
					if q.dot(l) < tief + 0.05:
						summe += q
						zahl += 1
				wo = summe / zahl
	return [best, hin, wo]


static func grenze(seite: String, bei: float) -> float:
	var a: PackedFloat32Array = _grenzen[seite]
	var f := clampf((bei - float(_grenzen["s0"])) / float(_grenzen["ds"]), 0.0, a.size() - 1.001)
	var i := int(f)
	return lerpf(a[i], a[i + 1], f - i)


## Strömung: in der Mitte volle 0,9 m/s, am Ufer nur noch ein Viertel
func _strom(bei: float, quer: float, ac: Vector2) -> Vector2:
	var li := grenze("links", bei)
	var re := grenze("rechts", bei)
	var x := clampf((quer - (li + re) * 0.5) / maxf((re - li) * 0.5, 10.0), -1.0, 1.0)
	return -ac * Boats.STROM * (1.0 - 0.75 * x * x)


func telegraf(um: int) -> bool:
	var neu := clampi(stufe + um, 0, STUFEN.size() - 1)
	if neu == stufe:
		return false
	stufe = neu
	_warte = 1.3                     # so lange braucht der Maschinist, bis er quittiert
	return true


## Leinen los: Die Mannschaft drückt das Schiff vom Steg ab und schwenkt dabei das Ende in Fahrtrichtung zum Strom, sonst führe es geradeaus in
## den nächsten Lieger. ufer = Seite des Ufers (Boats._liege), voraus = Fahrtrichtung des Telegrafen
func ablegen(ufer: float, voraus := 1.0) -> void:
	var ac := boats._richtung(s)
	var d: Dictionary = b["d"]
	am_steg()
	ab_weg = Vector2(-ac.y, ac.x) * -ufer
	var bug := Vector2.from_angle(phi)
	abstoss = (float(d["breite"]) - float(d["rumpfbreite"])) * 0.5 + 1.8
	# Wer in Fahrtrichtung dicht davor liegt, muss seitlich frei werden. Den Rest des Wegs bringt der Schwenk
	var dir := signf(bug.dot(ac)) * voraus
	var frei := sin(SCHWENK) * _lang * 0.45
	for a: Dictionary in boats.boats:
		if a == b or a["node"] == null or not a.has("jetzt"):
			continue
		var la: Dictionary = a["jetzt"]
		var weit := (float(la["s"]) - s) * dir
		if weit > 0.0 and weit < (_lang + float(a["d"]["laenge"])) * 0.5 + 25.0 and absf(float(la["n"]) - n) < 25.0:
			var breit := (float(d["breite"]) + float(a["d"]["breite"])) * 0.5 + 1.5
			abstoss = maxf(abstoss, breit + (n - float(la["n"])) * ufer - frei)
	ab_dreh = signf(bug.cross(ab_weg)) * voraus * SCHWENK / abstoss


func rechnen(delta: float, lenken: float) -> void:
	var rest := minf(delta, 0.25)
	while rest > 0.0001:
		var dt := minf(rest, 1.0 / 50.0)
		rest -= dt
		_schritt(dt, lenken)


func _schritt(dt: float, lenken: float) -> void:
	if antwort != stufe:
		_warte -= dt
		if _warte <= 0.0:
			antwort = stufe
	var soll: float = RAD[antwort]
	rad += clampf((soll - rad) / 2.4, -1.0, 1.0) * dt
	ruder = move_toward(ruder, clampf(lenken, -1.0, 1.0), dt * 0.30)
	var ac := boats._richtung(s)
	var quer := Vector2(-ac.y, ac.x)
	var bug := Vector2.from_angle(phi)
	var stb := Vector2(-bug.y, bug.x)
	var fluss := _strom(s, n, ac)
	# Längs: Schub der Räder gegen den Widerstand; stehende Räder bremsen mit
	var a := clampf(0.004 * (rad - u) * absf(rad - u), -0.16, 0.16) - 0.0003 * (1.0 + 5.0 * flach) * u * absf(u)
	a -= u * absf(r) * 0.16
	u += a * dt
	# Drehen: Ruder im Fahrtstrom, bei wenig Fahrt hilft die Maschine mit gegenläufigem Schraubstrahl am Ruder (gedämpft)
	var dreh := ruder * u * (1.0 if u > 0.0 else 0.45) / (1.42 * _lang) + ruder * 0.021 * (1.0 - smoothstep(0.7, 2.6, absf(u)))
	# Liegt der Bug im ruhigen Wasser am Ufer und das Heck im Strom, dreht der Fluss das Schiff
	var vorn := _strom(s, n + bug.dot(quer) * _lang * 0.4, ac)
	var achtern := _strom(s, n - bug.dot(quer) * _lang * 0.4, ac)
	dreh += (vorn - achtern).dot(stb) / _lang * 0.8
	r += (dreh - r) * dt / clampf(0.45 * _lang / maxf(absf(u), 1.0), 6.0, 15.0)
	v += (-0.26 * _lang * r * clampf(absf(u) / 2.0, 0.0, 1.0) - v) * dt / 5.0
	grund = bug * u + stb * v + fluss
	if abstoss > 0.0:
		# Die Radkästen ragen drei Meter über den Rumpf hinaus. Führe das Schiff sofort an, bliebe es mit ihnen am Ponton hängen.
		# Darum rückt es erst quer ab, wie bei den Fahrplanschiffen; die Räder laufen dabei schon an.
		var weg := minf(0.5, 0.12 + abstoss * 0.2)
		abstoss -= weg * dt
		grund = ab_weg * weg
		r = ab_dreh * weg
	_grenzen_pruefen(dt, ac, quer, bug, stb)
	_festsitzen(dt, ac, quer, bug)
	var w := grund - fluss
	u = w.dot(bug)
	v = w.dot(stb)
	p += grund * dt
	phi = wrapf(phi + r * dt, -PI, PI)
	var q := boats.fluss(p, s)
	s = q.x
	n = q.y
	var kr := clampf(r / maxf(absf(u), 0.6) * signf(u), -0.02, 0.02)
	bogen = lerpf(bogen, kr, 1.0 - exp(-dt * absf(u) / 45.0))


## Wer mit dem Bug zwischen zwei Liegern oder quer vor einem Pfeiler steckt und weiter voraus gibt, käme nie los. Nach einigen Sekunden
## ohne Fahrt stößt die Mannschaft das Schiff ab: zur Flussmitte hin, und es dreht dabei in die Richtung des Ruders oder längs zum Fluss
func _festsitzen(dt: float, ac: Vector2, quer: Vector2, bug: Vector2) -> void:
	# Gemessen wird der wirkliche Weg in acht Sekunden, nicht die Geschwindigkeit: Zwischen zwei Hindernissen zittert sie
	_uhr += dt
	if hinweis != "" and abstoss <= 0.0:
		_klemm += dt
		if hinweis.contains("Brücke") or hinweis.begins_with("Durchfahrt"):
			_pfeiler_t += dt
	if not _duldung.is_empty() and absf(s - _duld_ort) > _lang:
		_duldung = {}
	if _uhr < 8.0:
		return
	var weg := Vector2(_stand.x, _stand.y).distance_to(p)
	# Der Strom drückt das Schiff an, es federt zurück und liegt wieder an: Auch eine kurze Berührung zählt, wenn es sonst nicht vom Fleck kommt
	var fest := _klemm > 0.5 and weg < 1.5 and absf(angle_difference(_stand.z, phi)) < 0.06
	var bruecke := _pfeiler_t > _klemm * 0.5
	_uhr = 0.0
	_klemm = 0.0
	_pfeiler_t = 0.0
	_stand = Vector3(p.x, p.y, phi)
	if not fest:
		_druck = Vector2.ZERO
		return
	var mitte := quer * signf((grenze("links", s) + grenze("rechts", s)) * 0.5 - n)
	ab_weg = (_druck.normalized() + mitte * 0.7).normalized()
	for br: Dictionary in _grenzen["oeffnungen"]:
		if absf(float(br["s"]) - s) < float(br["lang"]) + 12.0 and _daneben(br):
			ab_weg = ac * signf(s - float(br["s"]))
		elif bruecke and absf(float(br["s"]) - s) < float(br["lang"]) + _lang * 0.5 + 8.0:
			# quer vor den Pfeilern: gegen den Strom weg von der Brücke, und weit genug, um dabei ein Stück herumzukommen
			ab_weg = (ac * signf(s - float(br["s"])) + mitte * 0.3).normalized()
	abstoss = 16.0 if bruecke else 7.0
	var parallel := bug.angle_to(ac if bug.dot(ac) > 0.0 else -ac)
	ab_dreh = 0.028 * (signf(ruder) if absf(ruder) > 0.3 else clampf(parallel * 4.0, -1.0, 1.0))
	_druck = Vector2.ZERO
	hinweis = "Festgefahren, die Mannschaft stößt das Schiff ab"


func _grenzen_pruefen(dt: float, ac: Vector2, quer: Vector2, bug: Vector2, stb: Vector2) -> void:
	hinweis = ""
	var eng := INF
	var ac2 := boats._richtung(s + 20.0)
	var kr := ac.angle_to(ac2) / 20.0                # Krümmung des Flusses, damit Bug und Heck im Bogen richtig liegen
	var d: Dictionary = b["d"]
	# nur prüfen, was in Reichweite liegt: meist nichts davon
	var brs: Array = []
	for br: Dictionary in _grenzen["oeffnungen"]:
		if absf(float(br["s"]) - s) < 95.0:
			brs.append(br)
	var sts: Array = []
	for st: Array in _stege:
		if absf(float(st[0]) - s) < 60.0:
			sts.append(st)
	for q: Vector2 in _rumpf:
		var o := bug * q.x + stb * q.y
		var l := o.dot(ac)
		var sq := s + l
		var nq := n + o.dot(quer) - 0.5 * kr * l * l
		var re := grenze("rechts", sq) - FLACH
		var li := grenze("links", sq) + FLACH
		eng = minf(eng, minf(re - nq, nq - li))
		if nq > re:
			_schub(o, -quer, nq - re, dt, Vector2.ZERO, "Flaches Wasser am Ufer")
		elif nq < li:
			_schub(o, quer, li - nq, dt, Vector2.ZERO, "Flaches Wasser am Ufer")
		if sq > boats.karte.y - 260.0:
			_schub(o, -ac, sq - boats.karte.y + 260.0, dt, Vector2.ZERO, "Hier endet die Fahrt, bitte wenden")
		elif sq < boats.karte.x + 260.0:
			_schub(o, ac, boats.karte.x + 260.0 - sq, dt, Vector2.ZERO, "Hier endet die Fahrt, bitte wenden")
		for br: Dictionary in brs:
			var ds := absf(sq - float(br["s"]))
			var lang := float(br["lang"]) - float(_duldung.get(br["s"], 0.0))
			if ds > lang + 1.5:
				continue
			var ab := nq - float(br["mitte"])
			var dn := absf(ab) - float(br["halb"])
			if zu_hoch(d, br):
				dn = 99.0
			if dn <= 0.0:
				continue
			# Liegt das ganze Schiff neben der Öffnung, geht es nur auf seiner eigenen Seite wieder hinaus. Nach den einzelnen Punkten
			# entschieden, zöge quer unter der Brücke die eine Bordwand stromauf und die andere stromab, und es käme nie frei
			if _daneben(br):
				var hier := signf(s - float(br["s"]))
				_schub(o, ac * hier, lang - (sq - float(br["s"])) * hier, dt, Vector2.ZERO, "Dieses Schiff ist zu hoch für die Brücke" if dn > 90.0 else "Durchfahrt nur in der mittleren Öffnung")
				continue
			# Vor dem Pfeiler schiebt die runde Vorlage den Rumpf zur Öffnung hin, sonst zurück
			var vor := ac * signf(sq - float(br["s"]))
			if dn < 5.0:
				var ecke := (vor * dn + quer * -signf(ab) * maxf(lang + 1.5 - ds, 0.0)).normalized()
				_schub(o, ecke, minf(dn, maxf(lang + 1.5 - ds, 0.0)), dt, Vector2.ZERO, "Brückenpfeiler: durch die Mitte fahren")
			elif lang - ds > 0.0:
				_schub(o, vor, lang - ds, dt, Vector2.ZERO, "Dieses Schiff ist zu hoch für die Brücke" if dn > 90.0 else "Durchfahrt nur in der mittleren Öffnung")
	flach = 1.0 - smoothstep(0.0, 7.0, eng)
	# Umgekehrt: Ecken von Pfeilern, die zwischen zwei Punkten des Umrisses in den Rumpf ragen
	for br: Dictionary in brs:
		if not zu_hoch(d, br):
			for x: float in [-1.0, 1.0]:
				for y: float in [-1.0, 1.0]:
					_gegenecke(boats.punkt(float(br["s"]) + x * float(br["lang"]), float(br["mitte"]) + y * (float(br["halb"]) + 1.0)), bug, stb, dt, Vector2.ZERO, "Brückenpfeiler: durch die Mitte fahren")
	var eigen: Array = []
	for st: Array in sts:
		if eigen.is_empty():
			eigen = _lage_teile(b["key"], Vector2.ZERO, bug)
		var steg := _schieben(st, -p)
		for t: Array in eigen:
			var k := _naehe(t, steg, 0.0)
			if not k.is_empty():
				_schub(k[2], k[1], -float(k[0]) - float(st[3]), dt, Vector2.ZERO, "Anleger")
	for a: Dictionary in boats.boats:
		if a == b or a["node"] == null or not a.has("jetzt"):
			continue
		var la: Dictionary = a["jetzt"]
		var reich := (_lang + float(a["d"]["laenge"])) * 0.5 + 4.0
		if absf(float(la["s"]) - s) > 110.0:
			continue
		var pa := boats.punkt(la["s"], la["n"])
		if pa.distance_to(p) > reich:
			continue
		var aa := boats._richtung(la["s"])
		var qa := Vector2(-aa.y, aa.x)
		if eigen.is_empty():
			eigen = _lage_teile(b["key"], Vector2.ZERO, bug)
		var va := aa * float(la["vs"]) + qa * float(la["vn"])
		for f: Array in _lage_teile(a["key"], pa - p, aa * cos(la["w"]) + qa * sin(la["w"])):
			for t: Array in eigen:
				var k := _naehe(t, f, RAND)
				if not k.is_empty():
					_schub(k[2], k[1], RAND - float(k[0]), dt, va, "Vorsicht, " + String(a["d"]["name"]), RAND)


## Liegt die Schiffsmitte neben der Durchfahrt dieser Brücke?
func _daneben(br: Dictionary) -> bool:
	return absf(n - float(br["mitte"])) > float(br["halb"]) + 5.0


## Halbe Breite des eigenen Rumpfs an der Stelle x (vor der Mitte positiv) und wie schräg die Bordwand dort steht, für Pfeilerecken.
## Am Radkasten läuft sie schräg hinaus: Als senkrechte Stufe gerechnet, steckte die Ecke auf einen Schlag zwei Meter tief im Kasten.
static func _bordwand(d: Dictionary, x: float, h: float) -> Vector2:
	var halb := float(d["rumpfbreite"]) * 0.5 * clampf(minf(sqrt(maxf(h - x, 0.0) / 16.0), sqrt(maxf(h + x, 0.0) / 7.0)), 0.15, 1.0)
	if d["rad"] == null:
		return Vector2(halb, 0.0)
	var e := x - (h - float(d["rad"][0]))
	var mehr := float(d["breite"]) * 0.5 - halb
	var t := clampf(6.5 - absf(e), 0.0, 1.0)
	return Vector2(halb + mehr * t, -signf(e) * mehr if t > 0.0 and t < 1.0 else 0.0)


## Ragt ein fester Punkt in den eigenen Rumpf? Dann seitlich von ihm weg
func _gegenecke(q: Vector2, bug: Vector2, stb: Vector2, dt: float, fremd: Vector2, was: String) -> void:
	var e := q - p
	var x := e.dot(bug)
	var y := e.dot(stb)
	var h := _lang * 0.5
	if absf(x) > h - 1.0:
		return
	var bord := _bordwand(b["d"], x, h)
	var aussen := stb * (1.0 if y > 0.0 else -1.0) - bug * bord.y
	var tief := (bord.x - absf(y) - 0.15) / aussen.length()
	if tief > 0.0:
		_schub(e, -aussen.normalized(), tief, dt, fremd, was)


static func zu_hoch(d: Dictionary, br: Dictionary) -> bool:
	for x: Dictionary in _hoehen:
		if absf(float(x["s"]) - float(br["s"])) < 30.0:
			return float(d["hoehe_geklappt"]) + float(d.get("hub", 0.0)) > float(x["hoehe"])
	return false


static var _hoehen: Array = []           # Brücken mit lichter Höhe aus fahrrinne.json, setzt dampfer.gd


func _schub(o: Vector2, nrm: Vector2, tief: float, dt: float, fremd: Vector2, was: String, rand := 0.0) -> void:
	## Punkt o des Rumpfs steckt um tief in einem Hindernis, nrm zeigt hinaus: Fahrt dorthin wegnehmen und sanft herausschieben
	if tief <= 0.0:
		return
	if tief - rand > tiefste:
		tiefste = tief - rand
		tiefste_wo = "%s bei s=%.0f n=%.0f, Rumpfpunkt %.0f m längs" % [was, s, n, o.dot(Vector2.from_angle(phi))]
	_druck += nrm * dt
	var kreuz := o.x * nrm.y - o.y * nrm.x
	var ik := _lang * _lang / 10.0
	var k := 1.0 + kreuz * kreuz / ik
	var vn := (grund + Vector2(-o.y, o.x) * r - fremd).dot(nrm)
	if vn < 0.0:
		stoss = maxf(stoss, -vn)
		var j := -vn / k
		grund += nrm * j
		r += kreuz / ik * j
	var x := minf(tief, 0.7 * dt) / k
	p += nrm * x
	phi += kreuz / ik * x
	if tief > 0.05 or hinweis == "":
		hinweis = was


## Lage für boats.gd (_stellen)
func lage(dienst: bool) -> Dictionary:
	var ac := boats._richtung(s)
	return {"s": s, "n": n, "w": wrapf(phi - ac.angle(), -PI, PI), "vs": grund.dot(ac), "vn": grund.dot(Vector2(-ac.y, ac.x)), "vw": r, "fest": false, "dienst": true,
		"gaeste": dienst, "wasser": u, "rad": rad, "bogen": bogen}


## Nächste Brücke voraus: {name, weit, s} oder leer
func bruecke_voraus() -> Dictionary:
	var ac := boats._richtung(s)
	var dir := signf(Vector2.from_angle(phi).dot(ac))
	var best := {}
	for br: Dictionary in _grenzen["oeffnungen"]:
		var w := (float(br["s"]) - s) * dir
		if w > -20.0 and w < 900.0 and (best.is_empty() or w < float(best["weit"])):
			best = {"name": br["name"], "weit": w, "s": br["s"], "mitte": br["mitte"], "halb": br["halb"]}
	return best
