class_name Vorgarten
extends Node3D
## Vorgärten der Stadtteile: Einfriedung an der Grundstücksgrenze, Pforte, Weg zur Haustür, Hecken und Sträucher.
##
## Lage und Art stehen in assets/stadtteile/gaerten/<kachel>.json (tools/stadtteile/gaerten.py). Aufruf in tile.gd nach den Gebäuden.
## Alles besteht aus wenigen Fertigteilen als MultiMesh: Zaunfelder, Pfeiler, Pforten und Wegplatten. Jedes Feld ist entlang des Hangs geschert,
## Stäbe und Pfeiler bleiben also senkrecht. Art 5 ist ein Gartenzaun ohne belegte Bauart: Stakete, Spitzlatten, Jägerzaun oder Maschendraht nach
## Los je Grundstück, lange Fronten zerfallen dafür in Stücke um 19 m. Sockel, Pfeiler, Wege, Zaunkarten und die gröbste Strauchstufe liegen in 128-m-Feldern bis SICHT, weiter
## weg steht kein Zaun. Echte Stäbe, Latten, feine Sträucher und alle Schatten gibt es nur in einem Vorrat, der mit der Kamera mitwandert.

const DIR := "res://assets/stadtteile/gaerten/"
const FELD := 128.0               # Feldgröße der groben Stufe
const RASTER := 16.0              # Feldgröße des Vorrats um die Kamera
const RASTER_GRUEN := 8.0         # dasselbe für Sträucher: Ihre feinste Stufe hat 2.200 Dreiecke und ist nur wenige Meter weit zu sehen
const NAH := 44.0                 # so weit reicht der Vorrat mindestens
const SICHT := 150.0
const LANG := 2.6                 # Länge eines Zaunfelds
const PFORTE := 1.2
enum {EISEN = 1, LATTEN = 2, MAUER = 3, HECKE = 4, ZAUN = 5}
# Bauteile je Bauart: Namensendung -> [Sockel, eigener Pfosten, Werkstofffarbe HOLZ oder METALL, Pfortenflügel, Höhe]
const BAUART := {"1": [true, "1", false, "1", 1.42], "1b": [true, "1b", false, "1", 1.40], "2": [false, "2", true, "2", 1.10], "2b": [false, "2", true, "2", 1.12],
	"2c": [false, "2", true, "2", 0.98], "2d": [false, "2d", false, "1", 1.25], "3": [true, "3", false, "1", 1.70]}
const PARZELLE := 19.0
const GARTENMODUL := "res://scripts/park_gardens.gd"      # Heckenmodul; fehlt es im Stand, stehen einzelne Heckenpflanzen als Rückfall
const SICHT_HECKE := 250.0

const STEINE := [Color(0.86, 0.76, 0.60), Color(0.74, 0.66, 0.54), Color(0.62, 0.58, 0.52), Color(0.80, 0.74, 0.64)]
const METALL := [Color(0.030, 0.034, 0.036), Color(0.030, 0.034, 0.036), Color(0.036, 0.062, 0.046), Color(0.070, 0.074, 0.076), Color(0.085, 0.050, 0.034)]
const HOLZ := [Color(0.255, 0.165, 0.095), Color(0.175, 0.115, 0.072), Color(0.225, 0.205, 0.178), Color(0.350, 0.332, 0.290), Color(0.092, 0.140, 0.098), Color(0.200, 0.182, 0.155), Color(0.290, 0.190, 0.105)]

static var enabled := OS.has_environment("MAP44_VORGARTEN")      # Vorgabe aus, bis die Kosten je Bild gemessen und die Hecken umgestellt sind
static var _netze := {}           # Bauteil -> Mesh
static var _schloss := Mutex.new()

var _hoehe: Callable              # (x, z) -> Bodenhöhe
var _teile := {}                  # [Bauteil, Feld x, Feld z] -> [[Transform3D], [Color]]
var _gruen := {}                  # [Strauchmodell, Feld x, Feld z] -> [Transform3D]
var _fein := {}                   # Bauteil oder Strauchmodell -> {Rasterfeld: Puffer}
var _vorrat: Array = []           # [Instanz, {Rasterfeld: Puffer}, Zahlen je Stück, Feldgröße, Strauchstufe oder -1]
var _reihe := 0                   # nächster Vorrat, der nach einer Bewegung neu gefüllt wird
var _ort := Vector2(1e9, 0.0)
var _grenzen := Rect2()
var _fest := PackedVector3Array()
var _ringe := {}                  # Kennung -> Ecken aller Teile des Hauses, nur während des Baus
var _grund := {}                  # 32-m-Feld -> [[Umriss, Grundriss]]
var _modul := false               # Hecken gehen als Linienzüge an das Heckenmodul
var _schnitt: Array = []          # [{art, hoehe, breite, punkte}] für das Heckenmodul


static func einbauen(tile: Tile) -> void:
	var pfad := DIR + tile.key + ".json"
	if not enabled or World.quitting or not FileAccess.file_exists(pfad):
		return
	var g := Vorgarten.new()
	g.name = "Vorgarten"
	tile._mods.append(g)
	var tueren: Array = tile.buildings.get("haustueren") if "haustueren" in tile.buildings else []
	g.build(JSON.parse_string(FileAccess.get_file_as_string(pfad)), tueren, tile.city["buildings"], tile.terrain.height_at, tile.terrain)
	tueren.clear()                                       # die Türliste braucht danach niemand mehr


func build(zuege: Array, tueren: Array, haeuser: Array, hoehe: Callable, gelaende: Terrain = null) -> void:
	_hoehe = hoehe
	_modul = _modul or (gelaende != null and ResourceLoader.exists(GARTENMODUL))
	var tuer := {}                # Kennung -> [[Fußpunkt, Normale]]
	for t: Array in tueren:
		if not tuer.has(t[0]):
			tuer[t[0]] = []
		(tuer[t[0]] as Array).append([Vector2(t[1].x, t[1].z), Vector2(t[2].x, t[2].z)])
	var mitte := {}
	_ringe = {}
	_grund = {}
	for b: Dictionary in haeuser:
		if not mitte.has(b["gid"]):
			mitte[b["gid"]] = Vector2(b["pos"][0], b["pos"][1])
		if not tuer.is_empty() and b.has("rings"):
			_merke_grundriss(b)
	var je := {}
	for z: Array in zuege:
		if not je.has(z[0]):
			je[z[0]] = []
		(je[z[0]] as Array).append(z)
	for gid: String in je:
		_haus(gid, je[gid], tuer.get(gid, []), mitte.get(gid, Vector2.INF))
	_ringe = {}
	_grund = {}
	_ausgeben()
	if gelaende != null and not _schnitt.is_empty():      # ein Aufruf je Kachel, das Modul teilt selbst in Felder
		load(GARTENMODUL).hecken(self, gelaende, _schnitt, SICHT_HECKE)
		_schnitt = []


func _haus(gid: String, zuege: Array, tueren: Array, mitte: Vector2) -> void:
	var los := absi(hash(gid))
	var linien: Array = []
	for z: Array in zuege:
		var p := PackedVector2Array()
		var c: Array = z[4]
		for i in range(0, c.size(), 2):
			p.append(Vector2(c[i], c[i + 1]))
		linien.append(p)
	# Pforten: je Haustür der nächste Punkt der Grenze. Ohne bekannte Tür eine vor der Hausmitte
	var ziele: Array = tueren if not tueren.is_empty() else ([[mitte, Vector2.ZERO]] if mitte.is_finite() else [])
	var auf := {}                 # Nummer des Zugs -> Lagen der Pforten
	for t: Array in ziele:
		var best := [-1, 0.0, 18.0]
		for i in linien.size():
			var n := _naechste(linien[i], t[0])
			if n[1] < best[2]:
				best = [i, n[0], n[1]]
		if best[0] < 0:
			continue
		var linie := PackedVector2Array()
		if not tueren.is_empty():
			var weg := _fuehrung(gid, linien, best, t[0], t[1])
			if weg.is_empty():
				continue                              # Tür zum Hof ohne freien Weg zur Straße
			best = weg[0]
			linie = weg[1]
		var da: Array = auf.get(best[0], [])
		if da.all(func(x: float) -> bool: return absf(x - float(best[1])) > PFORTE + 1.0):
			auf[best[0]] = da + [best[1]]
			_weg(linien[best[0]], best[1], linie, float(zuege[best[0]][3]) * 0.1)
	if auf.is_empty() and not tueren.is_empty() and mitte.is_finite():      # keine Tür erreichbar: eine Pforte vor der Hausmitte
		for i in linien.size():
			var n := _naechste(linien[i], mitte)
			if n[1] < 18.0 and auf.is_empty():
				auf[i] = [n[0]]
	for i in linien.size():
		var z: Array = zuege[i]
		var lagen: Array = auf.get(i, [])
		lagen.sort()
		_zug(linien[i], int(z[1]), float(z[2]) * 0.1, float(z[3]) * 0.1, los + i * 977, lagen)


static func _bauart(art: int, los: int) -> String:
	match art:
		EISEN: return ["1", "1", "1b"][los / 11 % 3]
		LATTEN: return ["2", "2b"][los / 11 % 2]
		ZAUN: return ["2", "2b", "2b", "2c", "2c", "2d", "2d"][los / 11 % 7]
		MAUER: return "3"
	return ""


## Ein Stück Einfriedung. auf: Lagen der Pforten entlang des Zugs, aufsteigend
func _zug(p: PackedVector2Array, art: int, hecke: float, tief: float, los: int, auf: Array) -> void:
	var lang := 0.0
	for k in p.size() - 1:
		lang += p[k].distance_to(p[k + 1])
	# Grundstücke: Gartenzäune und Hecken langer Fronten wechseln, Eisenzaun und Mauer bleiben je Haus gleich
	var teile := 1 if art == EISEN or art == MAUER else maxi(1, roundi(lang / PARZELLE))
	var stoss := [0.0]
	for i in range(1, teile):
		stoss.append(lang * (i + 0.35 * (TreeModels.hash01(p[0].x + i * 7.0, p[0].y) - 0.5)) / teile)
	stoss.append(lang)
	for i in teile:
		var l := absi(hash([los, i])) if teile > 1 else los
		var bau := _bauart(art, l)
		var stein: Color = STEINE[l % STEINE.size()]
		var farbe: Color = METALL[l / 7 % METALL.size()]
		if bau == "2d":
			farbe = [Color(0.18, 0.185, 0.18), Color(0.060, 0.105, 0.070)][l / 7 % 2]      # verzinkt oder grün beschichtet
		elif bau != "" and BAUART[bau][2]:
			farbe = HOLZ[l / 7 % HOLZ.size()]
		var von: float = stoss[i]
		var bis: float = stoss[i + 1]
		var h := hecke
		if hecke > 0.0 and art == HECKE:                       # jedes Grundstück schneidet anders, dazwischen bleibt eine Fuge
			h = hecke * lerpf(0.84, 1.12, fposmod(l * 0.137, 1.0))
			if i > 0:
				von += lerpf(0.15, 0.55, fposmod(l * 0.311, 1.0))
		_parzelle(p, von, bis, art, bau, h, tief, stein, farbe, auf)


func _parzelle(p: PackedVector2Array, von: float, bis: float, art: int, bau: String, hecke: float, tief: float, stein: Color, farbe: Color, auf: Array) -> void:
	var s := 0.0
	for k in p.size() - 1:
		var a := p[k]
		var b := p[k + 1]
		var l := a.distance_to(b)
		if l < 0.05:
			continue
		var d := (b - a) / l
		var stuecke := []
		var x := maxf(von - s, 0.0)
		var ende := minf(bis - s, l)
		for o: float in auf:
			if o < s or o > s + l or o < von or o > bis:
				continue
			stuecke.append([x, o - s - PFORTE * 0.5])
			x = o - s + PFORTE * 0.5
			_pforte(a + d * (o - s), d, bau, stein, farbe)
		stuecke.append([x, ende])
		for q: Array in stuecke:
			var x0: float = q[0]
			var x1: float = q[1]
			if x1 - x0 < 0.15:
				continue
			if bau != "":
				var n := maxi(1, roundi((x1 - x0) / LANG))
				for i in n:
					_feld(a + d * lerpf(x0, x1, float(i) / n), a + d * lerpf(x0, x1, float(i + 1) / n), bau, stein, farbe)
				_setze("pfosten_" + BAUART[bau][1], a + d * x1, d, stein if BAUART[bau][0] and bau != "1b" else farbe)
			if hecke > 0.0:
				_heckenzeile(a + d * x0, a + d * x1, hecke, 0.42 if art == HECKE else 0.8)
			elif tief > 3.2:
				_straeucher(a + d * x0, a + d * x1, tief)
			if art != HECKE or not _modul:                     # das Heckenmodul bringt seine feste Form mit
				_sperre(a + d * x0, a + d * x1, hecke if art == HECKE else float(BAUART[bau][4]))
		s += l


func _feld(a: Vector2, b: Vector2, bau: String, stein: Color, farbe: Color) -> void:
	var ya: float = _hoehe.call(a.x, a.y)
	var yb: float = _hoehe.call(b.x, b.y)
	var m := (a + b) * 0.5
	var t := (b - a).normalized()
	var xf := Transform3D(Basis(Vector3(b.x - a.x, yb - ya, b.y - a.y), Vector3.UP, Vector3(-t.y, 0.0, t.x)), Vector3(m.x, (ya + yb) * 0.5, m.y))
	var alt := lerpf(0.80, 1.10, TreeModels.hash01(m.x * 1.7, m.y))      # jedes Feld verwittert etwas anders
	if BAUART[bau][0]:
		_lege("sockel_" + bau, xf, _ton(stein, lerpf(1.0, alt, 0.5)))
	if bau != "3":
		_lege("gitter_" + bau, xf, _ton(farbe, alt))


static func _ton(c: Color, f: float) -> Color:
	return Color(c.r * f, c.g * f, c.b * f)


func _setze(teil: String, p: Vector2, t: Vector2, farbe: Color) -> void:
	_lege(teil, Transform3D(Basis(Vector3(t.x, 0.0, t.y), Vector3.UP, Vector3(-t.y, 0.0, t.x)), Vector3(p.x, _hoehe.call(p.x, p.y), p.y)), farbe)


func _lege(teil: String, xf: Transform3D, farbe: Color) -> void:
	if not teil.begins_with("weg"):
		_merke(teil, xf, farbe)
	if teil.begins_with("fluegel"):
		return
	var k := [teil, floori(xf.origin.x / FELD), floori(xf.origin.z / FELD)]
	if not _teile.has(k):
		_teile[k] = [[], []]
	_teile[k][0].append(xf)
	_teile[k][1].append(farbe)


static func _gruenzeug(teil: String) -> bool:
	return teil.begins_with("strauch") or teil.begins_with("hecke")


func _merke(teil: String, xf: Transform3D, farbe := Color.TRANSPARENT) -> void:
	## Für den Vorrat: fertige Pufferzahlen je Rasterfeld, mit Farbe 16 Zahlen je Stück, ohne 12
	if not _fein.has(teil):
		_fein[teil] = {}
	var felder: Dictionary = _fein[teil]
	var mass := RASTER_GRUEN if _gruenzeug(teil) else RASTER
	var k := Vector2i(floori(xf.origin.x / mass), floori(xf.origin.z / mass))
	var p: PackedFloat32Array = felder.get(k, PackedFloat32Array())
	var b := xf.basis
	p.append_array(PackedFloat32Array([b.x.x, b.y.x, b.z.x, xf.origin.x, b.x.y, b.y.y, b.z.y, xf.origin.y, b.x.z, b.y.z, b.z.z, xf.origin.z]))
	if farbe.a > 0.0:
		p.append_array(PackedFloat32Array([farbe.r, farbe.g, farbe.b, 1.0]))
	felder[k] = p


func _pforte(p: Vector2, t: Vector2, bau: String, stein: Color, farbe: Color) -> void:
	## Pforte zwischen zwei Pfosten, verschieden weit offen. Der Flügel schlägt nach innen, links von der Laufrichtung liegt der Garten
	if bau == "":
		return
	var a := p - t * PFORTE * 0.5
	_setze("pfosten_" + BAUART[bau][1], a, t, stein if BAUART[bau][0] and bau != "1b" else farbe)
	var w := t.rotated(-lerpf(0.75, 1.40, TreeModels.hash01(p.x, p.y)))
	var m := a + t * 0.10 + w * 0.5
	_setze("fluegel_" + BAUART[bau][3], m, w, farbe)


func _merke_grundriss(b: Dictionary) -> void:
	var r := PackedVector2Array()
	for c: Array in b["rings"][0]:
		r.append(Vector2(c[0], c[1]))
	if r.size() < 3:
		return
	var ecken: PackedVector2Array = _ringe.get(b["gid"], PackedVector2Array())
	ecken.append_array(r)
	_ringe[b["gid"]] = ecken
	var k := Rect2(r[0], Vector2.ZERO)
	for c in r:
		k = k.expand(c)
	for x in range(floori(k.position.x / 32.0), floori(k.end.x / 32.0) + 1):
		for y in range(floori(k.position.y / 32.0), floori(k.end.y / 32.0) + 1):
			if not _grund.has(Vector2i(x, y)):
				_grund[Vector2i(x, y)] = []
			(_grund[Vector2i(x, y)] as Array).append([k, r])


## Nächster Platz für eine Pforte auf einem Grenzzug: [Lage entlang des Zugs, Abstand]
func _naechste(p: PackedVector2Array, ziel: Vector2) -> Array:
	var best := [0.0, INF]
	var s := 0.0
	for k in p.size() - 1:
		var l := p[k].distance_to(p[k + 1])
		if l > PFORTE + 0.8:
			var q := Geometry2D.get_closest_point_to_segment(ziel, p[k], p[k + 1])
			var d := q.distance_to(ziel)
			if d < best[1]:
				best = [clampf(s + p[k].distance_to(q), s + PFORTE * 0.5 + 0.3, s + l - PFORTE * 0.5 - 0.3), d]
		s += l
	return best


static func _punkt(p: PackedVector2Array, lage: float) -> Vector2:
	var s := 0.0
	for k in p.size() - 1:
		var l := p[k].distance_to(p[k + 1])
		if lage <= s + l:
			return p[k].lerp(p[k + 1], (lage - s) / maxf(l, 0.01))
		s += l
	return p[-1]


## Führt die Strecke durch kein Haus?
func _frei(a: Vector2, b: Vector2) -> bool:
	var k := Rect2(a, Vector2.ZERO).expand(b)
	var zug := PackedVector2Array([a, b])
	for x in range(floori(k.position.x / 32.0), floori(k.end.x / 32.0) + 1):
		for y in range(floori(k.position.y / 32.0), floori(k.end.y / 32.0) + 1):
			for e: Array in _grund.get(Vector2i(x, y), []):
				if not (e[0] as Rect2).intersects(k, true):
					continue
				var drin := 0.0
				for q: PackedVector2Array in Geometry2D.intersect_polyline_with_polygon(zug, e[1]):
					for i in q.size() - 1:
						drin += q[i].distance_to(q[i + 1])
				if drin > 0.35:
					return false
	return true


## Weg von der Grenze zur Tür, wenn nötig um das Haus herum: [[Zug, Lage der Pforte, Länge], Punkte von der Pforte bis zur Tür].
## Leer, wenn kein freier Weg bis 35 m Länge besteht, etwa bei Hoftüren in geschlossener Zeile
func _fuehrung(gid: String, linien: Array, best: Array, tuer: Vector2, norm: Vector2) -> Array:
	var von := _punkt(linien[best[0]], best[1])
	var schwelle := tuer + norm * 0.1
	var vor := tuer + norm * 1.3
	if norm.dot((von - tuer).normalized()) > 0.45:
		if _frei(von, tuer + norm * 0.4):
			return [best, PackedVector2Array([schwelle])]
	elif _frei(von, vor):
		return [best, PackedVector2Array([vor, schwelle])]
	if not _ringe.has(gid):
		return []
	var aussen := Geometry2D.offset_polygon(Geometry2D.convex_hull(_ringe[gid]), 1.2, Geometry2D.JOIN_MITER)
	if aussen.is_empty():
		return []
	var h: PackedVector2Array = aussen[0]
	var n := h.size()
	var offen := []
	for i in n:
		offen.append(_frei(h[i], h[(i + 1) % n]))
	var bis := []                     # je Ecke: [Länge von der Tür, Ecken in dieser Folge]
	bis.resize(n)
	for u in n:
		if not _frei(vor, h[u]):
			continue
		for sinn: int in [1, -1]:
			var l := vor.distance_to(h[u])
			var folge := [u]
			var v := u
			for schritt in n:
				if bis[v] == null or l < float(bis[v][0]):
					bis[v] = [l, folge.duplicate()]
				var w := posmod(v + sinn, n)
				if not offen[v if sinn == 1 else w]:
					break
				l += h[v].distance_to(h[w])
				v = w
				folge.append(v)
	var gut := [-1, 0.0, 35.0]
	var ecken := []
	for v in n:
		if bis[v] == null or float(bis[v][0]) >= gut[2]:
			continue
		for i in linien.size():
			var e := _naechste(linien[i], h[v])
			var l: float = float(bis[v][0]) + float(e[1])
			if l < gut[2] and _frei(h[v], _punkt(linien[i], e[0])):
				gut = [i, e[0], l]
				ecken = bis[v][1]
	if gut[0] < 0:
		return []
	var linie := PackedVector2Array()
	for i in range(ecken.size() - 1, -1, -1):
		linie.append(h[ecken[i]])
	linie.append_array(PackedVector2Array([vor, schwelle]))
	return [gut, linie]


## Weg von der Pforte zur Tür, rest = Punkte hinter der Pforte. Ohne bekannte Tür geht er gerade bis ans Haus
func _weg(p: PackedVector2Array, auf: float, rest: PackedVector2Array, tief: float) -> void:
	var s := 0.0
	for k in p.size() - 1:
		var l := p[k].distance_to(p[k + 1])
		if auf > s + l:
			s += l
			continue
		var d := (p[k + 1] - p[k]) / maxf(l, 0.01)
		var von := p[k] + d * (auf - s)
		var innen := Vector2(d.y, -d.x)
		var linie := PackedVector2Array([von - innen * 0.15])
		if rest.is_empty():
			linie.append(von + innen * tief)
		else:
			linie.append_array(rest)
		for i in linie.size() - 1:
			var a := linie[i]
			var b := linie[i + 1]
			var n := maxi(1, ceili(a.distance_to(b) / 1.2))
			for j in n:
				_feld_weg(a.lerp(b, float(j) / n), a.lerp(b, float(j + 1) / n))
		return


func _feld_weg(a: Vector2, b: Vector2) -> void:
	var ya: float = _hoehe.call(a.x, a.y)
	var yb: float = _hoehe.call(b.x, b.y)
	var t := (b - a).normalized()
	var m := (a + b) * 0.5
	_lege("weg", Transform3D(Basis(Vector3(b.x - a.x, yb - ya, b.y - a.y), Vector3.UP, Vector3(-t.y, 0.0, t.x)), Vector3(m.x, (ya + yb) * 0.5, m.y)), Color.WHITE)


func _heckenzeile(a: Vector2, b: Vector2, h: float, ab: float) -> void:
	var l := a.distance_to(b)
	var t := (b - a) / l
	var innen := Vector2(t.y, -t.x) * ab
	var n := maxi(1, roundi(l / 1.05))
	if _modul:
		_heckenzug(a + innen, b + innen, h, n)
		return
	for i in n:
		var p := a + t * (i + 0.5) * l / n + innen
		var r := TreeModels.hash01(p.x, p.y)
		if fposmod(r * 31.0, 1.0) < 0.03 and n > 4:      # eingegangene Pflanze
			continue
		var bs := Basis(Vector3.UP, atan2(-t.y, t.x) + (PI if r > 0.5 else 0.0)) * Basis.from_scale(Vector3(l / n * 1.06, h * lerpf(0.90, 1.09, r), lerpf(0.72, 1.05, fposmod(r * 7.3, 1.0))))
		_pflanze("hecke_a", Transform3D(bs, Vector3(p.x, float(_hoehe.call(p.x, p.y)) - 0.05, p.y)))


## Linienzug für das Heckenmodul. Stößt er an den vorigen gleicher Höhe, wird daraus eine Ecke; eingegangene Pflanzen lassen eine Lücke
func _heckenzug(a: Vector2, b: Vector2, h: float, n: int) -> void:
	var stuecke := [[a]]
	for i in n:
		var p := a.lerp(b, (i + 0.5) / n)
		if n > 4 and i > 0 and i < n - 1 and fposmod(TreeModels.hash01(p.x, p.y) * 31.0, 1.0) < 0.03:
			stuecke[-1].append(a.lerp(b, float(i) / n))
			stuecke.append([a.lerp(b, float(i + 1) / n)])
	stuecke[-1].append(b)
	for s: Array in stuecke:
		var von: Vector2 = s[0]
		var bis: Vector2 = s[1]
		if von.distance_to(bis) < 0.4:
			continue
		if not _schnitt.is_empty() and absf(float(_schnitt[-1]["hoehe"]) - h) < 0.001:
			var punkte: Array = _schnitt[-1]["punkte"]
			var ende := Vector2(punkte[-1][0], punkte[-1][1])
			if ende.distance_to(von) < 0.9 and punkte.size() >= 2 and s == stuecke[0]:
				var vor := Vector2(punkte[-2][0], punkte[-2][1])
				var x: Variant = Geometry2D.line_intersects_line(ende, ende - vor, von, bis - von)      # Schnitt der beiden Achsen
				var ecke: Vector2 = x if x != null and (x as Vector2).distance_to(ende) < 1.2 else (ende + von) * 0.5
				punkte[-1] = [ecke.x, ecke.y]
				punkte.append([bis.x, bis.y])
				continue
		_schnitt.append({"art": "schnitt", "hoehe": h, "breite": clampf(h * 0.45, 0.45, 0.9), "punkte": [[von.x, von.y], [bis.x, bis.y]]})


func _straeucher(a: Vector2, b: Vector2, tief: float) -> void:
	var l := a.distance_to(b)
	var t := (b - a) / l
	var innen := Vector2(t.y, -t.x)
	var n := int(l / 2.4)
	for i in n:
		var q := a + t * (i + 0.5) * l / n
		var r := TreeModels.hash01(q.x, q.y)
		if r > 0.62:
			continue
		var r2 := fposmod(r * 17.7, 1.0)
		var p := q + innen * lerpf(1.0, minf(tief - 1.6, 2.2), r2) + t * (r2 - 0.5)
		var klein := r < 0.42
		var s := lerpf(0.5, 0.85, r2) if klein else lerpf(0.42, 0.6, r2)
		_pflanze("strauch_b" if klein else "strauch_a", Transform3D(Basis(Vector3.UP, r * TAU * 5.0).scaled(Vector3(s, s, s)), Vector3(p.x, float(_hoehe.call(p.x, p.y)) - 0.04, p.y)))


func _pflanze(modell: String, xf: Transform3D) -> void:
	_merke(modell, xf)
	var k := [modell, floori(xf.origin.x / FELD), floori(xf.origin.z / FELD)]
	if not _gruen.has(k):
		_gruen[k] = []
	(_gruen[k] as Array).append(xf)


func _sperre(a: Vector2, b: Vector2, h: float) -> void:
	var p := Vector3(a.x, float(_hoehe.call(a.x, a.y)) - 0.1, a.y)
	var q := Vector3(b.x, float(_hoehe.call(b.x, b.y)) - 0.1, b.y)
	var up := Vector3(0, h + 0.1, 0)
	_fest.append_array(PackedVector3Array([p, q, q + up, p, q + up, p + up]))


func _ausgeben() -> void:
	for k: Array in _teile:
		var xfs: Array = _teile[k][0]
		var mi := _instanz(_netz(k[0] + "_fern"), true)
		RenderUtil.fill_multimesh(mi.multimesh, xfs, Transform3D.IDENTITY, _teile[k][1])
		mi.visibility_range_end = SICHT + RenderUtil.half_extent(xfs)
		add_child(mi)
	_teile.clear()
	for k: Array in _gruen:
		var stufen := TreeModels.raw_lods(k[0])
		if stufen.size() < 3:
			continue
		var mi := _instanz(stufen[2], false)
		mi.material_override = TreeModels.shrub_material(2)
		RenderUtil.fill_multimesh(mi.multimesh, _gruen[k])
		mi.visibility_range_end = SICHT + RenderUtil.half_extent(_gruen[k])
		add_child(mi)
	_gruen.clear()
	for teil: String in _fein:
		var strauch := _gruenzeug(teil)
		var netze := TreeModels.raw_lods(teil) if strauch else [_netz(teil + "_nah")]
		for l in netze.size():
			var mi := _instanz(netze[l], not strauch)
			mi.visible = false
			if strauch:
				mi.material_override = TreeModels.shrub_material(l)
			# Steine und die gröbste Strauchstufe stehen schon in den großen Feldern, hier werfen sie nur den Schatten
			if (strauch and l == 2) or teil.begins_with("sockel") or teil.begins_with("pfosten"):
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			elif not strauch:
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			# Jede Strauchstufe reicht nur so weit, wie der Shader sie zeigt. Die gröbste wirft hier nur Schatten, bis NAH genügt
			_vorrat.append([mi, _fein[teil], 12 if strauch else 16, RASTER_GRUEN if strauch else RASTER, l if strauch else -1])
			add_child(mi)
	_reihe = _vorrat.size()
	for teil: String in _fein:
		for k: Vector2i in _fein[teil]:
			var mass := RASTER_GRUEN if _gruenzeug(teil) else RASTER
			var r := Rect2(Vector2(k) * mass, Vector2(mass, mass))
			_grenzen = _grenzen.merge(r) if _grenzen.has_area() else r
	_grenzen = _grenzen.grow(NAH + 24.0)
	if _fest.size() >= 3:
		var body := StaticBody3D.new()
		body.collision_layer = 1
		var cs := CollisionShape3D.new()
		var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true
		sh.set_faces(_fest)
		cs.shape = sh
		body.add_child(cs)
		add_child(body)
		_fest = PackedVector3Array()


static func _instanz(netz: Mesh, farbig: bool) -> MultiMeshInstance3D:
	var mi := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = farbig
	mm.mesh = netz
	mi.multimesh = mm
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


func _process(_delta: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or _vorrat.is_empty():
		return
	var p := Vector2(cam.global_position.x, cam.global_position.z)
	if p.distance_squared_to(_ort) > 16.0 and (_grenzen.has_point(p) or _grenzen.has_point(_ort)):      # beim Verlassen einmal leeren
		_ort = p
		_reihe = 0
	for i in 3:                    # auf mehrere Bilder verteilt
		if _reihe >= _vorrat.size():
			return
		_fuelle(_vorrat[_reihe], cam.global_position.y)
		_reihe += 1


func _fuelle(v: Array, hoehe: float) -> void:
	var mi: MultiMeshInstance3D = v[0]
	var felder: Dictionary = v[1]
	var schritt: int = v[2]
	var mass: float = v[3]
	var buf := PackedFloat32Array()
	# Reichweite der Strauchstufe erst hier lesen, sie hängt an der eingestellten Grafikstufe
	var sicht: float = NAH if int(v[4]) < 0 else minf(NAH, (TreeModels.shrub_material(v[4]).get_shader_parameter("band") as Vector4).w)
	var weit := sicht + 4.0 + mass * 0.71
	var r := ceili(weit / mass)
	var c := Vector2i((_ort / mass).floor())
	for x in range(c.x - r, c.x + r + 1):
		for z in range(c.y - r, c.y + r + 1):
			var k := Vector2i(x, z)
			if felder.has(k) and ((Vector2(k) + Vector2(0.5, 0.5)) * mass).distance_squared_to(_ort) < weit * weit:
				buf.append_array(felder[k])
	var n := buf.size() / schritt
	mi.visible = n > 0
	if n == 0:
		return
	var mm := mi.multimesh
	if n > mm.instance_count:
		mm.instance_count = n + 24
	buf.resize(mm.instance_count * schritt)
	mm.buffer = buf
	mm.visible_instance_count = n
	mi.custom_aabb = AABB(Vector3(_ort.x - 70.0, hoehe - 70.0, _ort.y - 70.0), Vector3(140.0, 140.0, 140.0))


# ---- Fertigteile: x von -0,5 bis 0,5 über die Feldlänge, y und z in Metern ----

static func _netz(teil: String) -> Mesh:
	_schloss.lock()
	if _netze.is_empty():
		_baukasten()
	var m: Mesh = _netze.get(teil)
	_schloss.unlock()
	return m


static func _stoff(textur: String, rau: float, metall := 0.0) -> StandardMaterial3D:
	var m: StandardMaterial3D = TexLib.tri_material(textur, 1.0).duplicate() if textur != "" else StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = false
	if textur == "":
		m.roughness = rau
		m.metallic = metall
	return m


## Zaunfeld als halb durchsichtige Karte: Die verkleinerten Stufen mitteln Stab und Lücke, so flimmert in der Ferne nichts.
## muster(Länge ab Feldanfang in m, Höhe in m) -> bool
static func _karte(y0: float, y1: float, muster: Callable) -> StandardMaterial3D:
	var img := Image.create(256, 64, true, Image.FORMAT_RGBA8)
	img.fill(Color(1, 1, 1, 0))
	for x in 256:
		for y in 64:
			if muster.call((x + 0.5) / 256.0 * LANG, lerpf(y1, y0, (y + 0.5) / 64.0)):
				img.set_pixel(x, y, Color.WHITE)
	var m := _kartenstoff(img)
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA      # im Nahbereich stehen echte Stäbe
	m.distance_fade_min_distance = 26.0
	m.distance_fade_max_distance = 38.0
	return m


static func _kartenstoff(img: Image) -> StandardMaterial3D:
	img.generate_mipmaps()
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.vertex_color_use_as_albedo = true
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.roughness = 0.7
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


## Stäbe im gleichen Abstand und waagerechte Holme
static func _reihe_aus(zahl: int, breite: float, holme: Array) -> Callable:
	return func(x: float, h: float) -> bool:
		return absf(fposmod(x / LANG * zahl, 1.0) - 0.5) * LANG / zahl < breite * 0.5 or holme.any(func(q: float) -> bool: return absf(h - q) < 0.022)


static func _baukasten() -> void:
	var stein := _stoff("sandstone", 0.9)
	var eisen := _stoff("", 0.55, 0.35)
	var holz := _stoff("", 0.85)
	var platte := _stoff("sidewalk", 0.9)
	var f := 1.0 / LANG
	# Sockel mit Abdeckplatte, am Feldanfang ein Pfeiler
	var s := Netz.new()
	s.kasten(Vector3(0, 0.12, 0), Vector3(1.0, 0.64, 0.26))
	s.kasten(Vector3(0, 0.47, 0), Vector3(1.0, 0.07, 0.32))
	s.pfeiler(-0.5, 0.36 * f, 0.36, 1.52)
	_netze["sockel_1_fern"] = s.fertig(stein)
	s = Netz.new()
	s.pfeiler(0.0, 0.36, 0.36, 1.52)
	_netze["pfosten_1_fern"] = s.fertig(stein)
	# Mauer mit Abdeckung
	s = Netz.new()
	s.kasten(Vector3(0, 0.72, 0), Vector3(1.0, 1.84, 0.30))
	s.kasten(Vector3(0, 1.68, 0), Vector3(1.0, 0.09, 0.40))
	_netze["sockel_3_fern"] = s.fertig(stein)
	s = Netz.new()
	s.pfeiler(0.0, 0.42, 0.42, 1.92)
	_netze["pfosten_3_fern"] = s.fertig(stein)
	s = Netz.new()
	s.kasten(Vector3(0, 0.50, 0), Vector3(0.11, 1.22, 0.11))
	_netze["pfosten_2_fern"] = s.fertig(holz)
	s = Netz.new()
	s.kasten(Vector3(0, -0.03, 0), Vector3(1.0, 0.13, 1.15))
	_netze["weg_fern"] = s.fertig(platte)
	for teil: String in ["sockel_1", "pfosten_1", "sockel_3", "pfosten_3", "pfosten_2"]:      # für den Schatten im Nahbereich
		_netze[teil + "_nah"] = _netze[teil + "_fern"]
	# Staketengitter: 17 Stäbe mit Spitze, zwei Holme
	var g := Netz.new()
	for i in 17:
		var x := (i + 1.0) / 18.0 - 0.5
		g.stab(x, 0.50, 1.36, 0.017 * f, 0.017, 0.07)
	for y: float in [0.62, 1.20]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.032, 0.014))
	_netze["gitter_1_nah"] = g.fertig(eisen)
	g = Netz.new()
	g.karte(0.50, 1.42)
	_netze["gitter_1_fern"] = g.fertig(_karte(0.50, 1.42, _reihe_aus(18, 0.02, [0.62, 1.20])))
	# Lattenzaun: 20 Latten vor zwei Riegeln, Holzpfosten am Feldanfang
	g = Netz.new()
	for i in 20:
		var x := (i + 0.5) / 20.0 - 0.5
		g.latte(x + 0.004 * f * sin(i * 5.1), 0.11, 1.09 + 0.012 * sin(i * 2.4), 0.075 * f, 0.022, 0.035, 0.0, _brett(i))
	for y: float in [0.32, 0.88]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.08, 0.045))
	g.kasten(Vector3(-0.5, 0.50, -0.02), Vector3(0.10 * f, 1.22, 0.10))
	_netze["gitter_2_nah"] = g.fertig(holz)
	g = Netz.new()
	g.karte(0.11, 1.10)
	_netze["gitter_2_fern"] = g.fertig(_karte(0.11, 1.10, _reihe_aus(20, 0.075, [0.32, 0.88])))
	# Spitzlatten mit weiterem Abstand
	g = Netz.new()
	for i in 17:
		g.latte((i + 0.5) / 17.0 - 0.5 + 0.005 * f * sin(i * 3.7), 0.10, 1.02 + 0.015 * sin(i * 1.9), 0.085 * f, 0.022, 0.035, 0.09, _brett(i + 5))
	for y: float in [0.30, 0.82]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.075, 0.045))
	g.kasten(Vector3(-0.5, 0.48, -0.02), Vector3(0.10 * f, 1.18, 0.10))
	_netze["gitter_2b_nah"] = g.fertig(holz)
	g = Netz.new()
	g.karte(0.10, 1.12)
	_netze["gitter_2b_fern"] = g.fertig(_karte(0.10, 1.12, _reihe_aus(17, 0.085, [0.30, 0.82])))
	# Jägerzaun: gekreuzte Halbrundlatten vor zwei Riegeln
	g = Netz.new()
	var schritt := LANG / 13.0
	for i in range(-5, 13):
		for z: float in [-1.0, 1.0]:
			var x0 := (i + 0.5) * schritt                  # Fuß der Latte, 0,86 m weiter der Kopf
			var a0 := clampf(-x0 / 0.86, 0.0, 1.0)
			var a1 := clampf((LANG - x0) / 0.86, 0.0, 1.0)
			if a1 - a0 < 0.05:
				continue
			var p := Vector3((x0 + 0.86 * a0) * f - 0.5, lerpf(0.10, 0.96, a0), 0.0)
			var q := Vector3((x0 + 0.86 * a1) * f - 0.5, lerpf(0.10, 0.96, a1), 0.0)
			if z < 0.0:
				p.x = -p.x
				q.x = -q.x
			g.schraege(p, q, 0.045, 0.030 + 0.009 * z, 0.018, f, _brett(i * 2 + int(z)))
	for y: float in [0.28, 0.76]:
		g.kasten(Vector3(0, y, 0.0), Vector3(1.0, 0.07, 0.035))
	g.kasten(Vector3(-0.5, 0.46, -0.03), Vector3(0.10 * f, 1.14, 0.10))
	_netze["gitter_2c_nah"] = g.fertig(holz)
	g = Netz.new()
	g.karte(0.10, 0.98)
	_netze["gitter_2c_fern"] = g.fertig(_karte(0.10, 0.98, func(x: float, h: float) -> bool:
		return absf(fposmod((x - h + 0.10) / schritt, 1.0) - 0.5) * schritt < 0.032 or absf(fposmod((x + h - 0.10) / schritt, 1.0) - 0.5) * schritt < 0.032 or absf(h - 0.28) < 0.035 or absf(h - 0.76) < 0.035))
	# Maschendraht: Geflecht als wiederholte Karte in allen Entfernungen, nah dazu Rohrpfosten und Spanndrähte
	g = Netz.new()
	g.kasten(Vector3(-0.5, 0.58, 0), Vector3(0.042 * f, 1.36, 0.042))
	for y: float in [0.10, 0.65, 1.20]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.007, 0.007))
	_netze["gitter_2d_nah"] = g.fertig(eisen)
	var masche := Image.create(32, 32, true, Image.FORMAT_RGBA8)
	masche.fill(Color(1, 1, 1, 0))
	for x in 32:
		for y in 32:
			var d := minf(absf(fposmod(x + y + 0.5, 32.0) - 16.0), absf(fposmod(x - y + 0.5, 32.0) - 16.0))
			if d < 1.6:
				masche.set_pixel(x, y, Color.WHITE)
	var draht := _kartenstoff(masche)
	draht.uv1_scale = Vector3(LANG / 0.07, 1.12 / 0.07, 1.0)
	g = Netz.new()
	g.karte(0.09, 1.21)
	_netze["gitter_2d_fern"] = g.fertig(draht)
	s = Netz.new()
	s.kasten(Vector3(0, 0.60, 0), Vector3(0.060, 1.44, 0.060))
	_netze["pfosten_2d_fern"] = s.fertig(eisen)
	# Eisenzaun mit niedrigem Sockel, Eisenpfosten und Ringfries
	s = Netz.new()
	s.kasten(Vector3(0, 0.02, 0), Vector3(1.0, 0.56, 0.24))
	s.kasten(Vector3(0, 0.32, 0), Vector3(1.0, 0.06, 0.30))
	_netze["sockel_1b_fern"] = s.fertig(stein)
	s = Netz.new()
	s.stab(0.0, 0.30, 1.46, 0.055, 0.055, 0.09)
	_netze["pfosten_1b_fern"] = s.fertig(eisen)
	g = Netz.new()
	for i in 20:
		g.stab((i + 0.5) / 20.0 - 0.5, 0.35, 1.22 if i % 2 == 0 else 1.32, 0.016 * f, 0.016, 0.06)
	for y: float in [0.46, 1.02, 1.17]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.028, 0.012))
	for i in 20:
		g.ring(Vector3(i / 20.0 - 0.5 + 0.0, 1.095, 0.0), 0.052, 0.010, f)
	g.stab(-0.5, 0.30, 1.46, 0.045 * f, 0.045, 0.09)
	_netze["gitter_1b_nah"] = g.fertig(eisen)
	g = Netz.new()
	g.karte(0.35, 1.40)
	_netze["gitter_1b_fern"] = g.fertig(_karte(0.35, 1.40, func(x: float, h: float) -> bool:
		var i := floori(x / LANG * 20.0)
		return (absf(x - (i + 0.5) * LANG / 20.0) < 0.010 and h < (1.28 if i % 2 == 0 else 1.38)) or absf(h - 0.46) < 0.02 or absf(h - 1.02) < 0.02 or absf(h - 1.17) < 0.02))
	for teil: String in ["sockel_1b", "pfosten_1b", "pfosten_2d"]:
		_netze[teil + "_nah"] = _netze[teil + "_fern"]
	# Pfortenflügel, 1 m breit, nur nah
	g = Netz.new()
	for i in 8:
		g.stab((i + 0.5) / 8.0 - 0.5, 0.10, 1.34, 0.017, 0.017, 0.07)
	for y: float in [0.16, 0.62, 1.20]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.034, 0.018))
	_netze["fluegel_1_nah"] = g.fertig(eisen)
	g = Netz.new()
	for i in 8:
		g.kasten(Vector3((i + 0.5) / 8.0 - 0.5, 0.60, 0.03), Vector3(0.075, 0.96, 0.022))
	for y: float in [0.32, 0.88]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.08, 0.04))
	_netze["fluegel_2_nah"] = g.fertig(holz)


## Jedes Brett ist etwas anders verwittert
static func _brett(i: int) -> float:
	return 0.90 + 0.16 * fposmod(i * 0.618 + 0.3, 1.0)


class Netz:
	var v := PackedVector3Array()
	var c := PackedColorArray()
	var n := PackedVector3Array()
	var u := PackedVector2Array()
	var i := PackedInt32Array()

	func viereck(a: Vector3, b: Vector3, c: Vector3, d: Vector3, norm: Vector3) -> void:
		## a, b, c, d von außen gesehen im Uhrzeigersinn
		var k := v.size()
		v.append_array(PackedVector3Array([a, b, c, d]))
		for q in 4:
			n.append(norm)
		u.append_array(PackedVector2Array([Vector2(0, 1), Vector2(0, 0), Vector2(1, 0), Vector2(1, 1)]))
		i.append_array(PackedInt32Array([k, k + 1, k + 2, k, k + 2, k + 3]))

	func faerbe(ab: int, ton: float, y0: float) -> void:
		## Farbe der seit ab angelegten Ecken: unten dunkel und leicht grün vom Spritzwasser
		while c.size() < ab:
			c.append(Color.WHITE)
		for k in range(ab, v.size()):
			var unten := 1.0 - smoothstep(y0, y0 + 0.35, v[k].y)
			c.append(Color(ton * lerpf(1.0, 0.52, unten), ton * lerpf(1.0, 0.60, unten), ton * lerpf(1.0, 0.50, unten)))

	func latte(x: float, y0: float, y1: float, b: float, d: float, z: float, sp: float, ton: float) -> void:
		## Zaunlatte mit Fuß y0 und Schulter y1, sp: Höhe der Spitze darüber
		var ab := v.size()
		kasten(Vector3(x, (y0 + y0 + 0.36) * 0.5, z), Vector3(b, 0.36, d))
		kasten(Vector3(x, (y0 + 0.36 + y1) * 0.5, z), Vector3(b, y1 - y0 - 0.36, d))
		if sp > 0.0:
			for s: float in [-1.0, 1.0]:
				var k := v.size()
				v.append_array(PackedVector3Array([Vector3(x - b * 0.5 * s, y1, z + d * 0.5 * s), Vector3(x, y1 + sp, z + d * 0.5 * s), Vector3(x + b * 0.5 * s, y1, z + d * 0.5 * s)]))
				n.append_array(PackedVector3Array([Vector3(0, 0, s), Vector3(0, 0, s), Vector3(0, 0, s)]))
				u.append_array(PackedVector2Array([Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]))
				i.append_array(PackedInt32Array([k, k + 1, k + 2]))
				var o := Vector3(x, y1 + sp, 0)
				var r := Vector3(x + b * 0.5 * s, y1, 0)
				var h := Vector3(0, 0, d * 0.5 * s)
				viereck(r + h + Vector3(0, 0, z), o + h + Vector3(0, 0, z), o - h + Vector3(0, 0, z), r - h + Vector3(0, 0, z), Vector3(s * 0.8, 0.6, 0))
		faerbe(ab, ton, y0)

	func schraege(p: Vector3, q: Vector3, b: float, z: float, d: float, f: float, ton: float) -> void:
		## Schräge Latte von p nach q: Vorder- und Rückseite und die beiden Kanten. f rechnet Meter in Feldlängen um
		var ab := v.size()
		var l := Vector3((q.x - p.x) / f, q.y - p.y, 0).normalized()
		var w := Vector3(-l.y, l.x, 0) * b * 0.5
		if w.y < 0.0:
			w = -w
		var e := Vector3(w.x * f, w.y, 0)
		if p.x > q.x:
			var tausch := p
			p = q
			q = tausch
		for s: float in [-1.0, 1.0]:
			var h := Vector3(0, 0, z + d * 0.5 * s)
			if s > 0.0:
				viereck(p - e + h, p + e + h, q + e + h, q - e + h, Vector3(0, 0, 1))
			else:
				viereck(q - e + h, q + e + h, p + e + h, p - e + h, Vector3(0, 0, -1))
		viereck(p + e + Vector3(0, 0, z + d * 0.5), p + e + Vector3(0, 0, z - d * 0.5), q + e + Vector3(0, 0, z - d * 0.5), q + e + Vector3(0, 0, z + d * 0.5), w.normalized())
		faerbe(ab, ton, 0.10)

	func ring(m: Vector3, r: float, b: float, f: float) -> void:
		## Flacher Ring aus acht Stücken, von beiden Seiten sichtbar
		for k in 8:
			var a := TAU * k / 8.0
			var z := TAU * (k + 1) / 8.0
			var e := func(w: float, g: float) -> Vector3: return m + Vector3(cos(w) * g * f, sin(w) * g, 0)
			viereck(e.call(a, r - b), e.call(z, r - b), e.call(z, r), e.call(a, r), Vector3(0, 0, 1))
			viereck(e.call(a, r), e.call(z, r), e.call(z, r - b), e.call(a, r - b), Vector3(0, 0, -1))

	func kasten(m: Vector3, g: Vector3) -> void:
		## Quader ohne Unterseite
		var h := g * 0.5
		for s: float in [-1.0, 1.0]:
			viereck(m + Vector3(-h.x * s, -h.y, h.z * s), m + Vector3(-h.x * s, h.y, h.z * s), m + Vector3(h.x * s, h.y, h.z * s), m + Vector3(h.x * s, -h.y, h.z * s), Vector3(0, 0, s))
			viereck(m + Vector3(h.x * s, -h.y, h.z * s), m + Vector3(h.x * s, h.y, h.z * s), m + Vector3(h.x * s, h.y, -h.z * s), m + Vector3(h.x * s, -h.y, -h.z * s), Vector3(s, 0, 0))
		viereck(m + Vector3(-h.x, h.y, h.z), m + Vector3(-h.x, h.y, -h.z), m + Vector3(h.x, h.y, -h.z), m + Vector3(h.x, h.y, h.z), Vector3.UP)

	func spitze(x: float, y: float, bx: float, bz: float, h: float) -> void:
		var o := Vector3(x, y + h, 0)
		for q: Array in [[Vector3(-bx, 0, bz), Vector3(bx, 0, bz), Vector3(0, bz, h)], [Vector3(bx, 0, bz), Vector3(bx, 0, -bz), Vector3(h, bx, 0)], [Vector3(bx, 0, -bz), Vector3(-bx, 0, -bz), Vector3(0, bz, -h)], [Vector3(-bx, 0, -bz), Vector3(-bx, 0, bz), Vector3(-h, bx, 0)]]:
			var k := v.size()
			v.append_array(PackedVector3Array([q[0] + Vector3(x, y, 0), o, q[1] + Vector3(x, y, 0)]))
			for r in 3:
				n.append((q[2] as Vector3).normalized())
				u.append(Vector2.ZERO)
			i.append_array(PackedInt32Array([k, k + 1, k + 2]))

	func stab(x: float, y0: float, y1: float, bx: float, bz: float, sp: float) -> void:
		var h := Vector3(bx, y1 - y0, bz) * 0.5
		var m := Vector3(x, (y0 + y1) * 0.5, 0)
		for s: float in [-1.0, 1.0]:
			viereck(m + Vector3(-h.x * s, -h.y, h.z * s), m + Vector3(-h.x * s, h.y, h.z * s), m + Vector3(h.x * s, h.y, h.z * s), m + Vector3(h.x * s, -h.y, h.z * s), Vector3(0, 0, s))
			viereck(m + Vector3(h.x * s, -h.y, h.z * s), m + Vector3(h.x * s, h.y, h.z * s), m + Vector3(h.x * s, h.y, -h.z * s), m + Vector3(h.x * s, -h.y, -h.z * s), Vector3(s, 0, 0))
		spitze(x, y1, bx * 0.9, bz * 0.9, sp)

	func pfeiler(x: float, bx: float, bz: float, h: float) -> void:
		kasten(Vector3(x, h * 0.5 - 0.12, 0), Vector3(bx, h - 0.06, bz))
		kasten(Vector3(x, h - 0.10, 0), Vector3(bx * 1.22, 0.09, bz * 1.22))
		spitze(x, h - 0.055, bx * 0.61, bz * 0.61, 0.11)

	func karte(y0: float, y1: float) -> void:
		viereck(Vector3(-0.5, y0, 0), Vector3(-0.5, y1, 0), Vector3(0.5, y1, 0), Vector3(0.5, y0, 0), Vector3(0, 0, 1))

	func fertig(m: Material) -> ArrayMesh:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v
		a[Mesh.ARRAY_NORMAL] = n
		a[Mesh.ARRAY_TEX_UV] = u
		if not c.is_empty():
			while c.size() < v.size():
				c.append(Color.WHITE)
			a[Mesh.ARRAY_COLOR] = c
		a[Mesh.ARRAY_INDEX] = i
		var netz := ArrayMesh.new()
		netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		netz.surface_set_material(0, m)
		return netz
