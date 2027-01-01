class_name Vorgarten
extends Node3D
## Vorgärten der Stadtteile: Einfriedung an der Grundstücksgrenze, Pforte, Weg zur Haustür, Hecken und Sträucher.
##
## Lage und Art stehen in assets/stadtteile/gaerten/<kachel>.json (tools/stadtteile/gaerten.py). Aufruf in tile.gd nach den Gebäuden.
## In Blasewitz legt tools/blasewitz/raum/einfriedung.py die Züge fest, dort steht hinter den Punkten das Aussehen des Hauses.
## Alles besteht aus wenigen Fertigteilen als MultiMesh: Zaunfelder, Pfeiler, Pforten und Wegplatten. Jedes Feld ist entlang des Hangs geschert,
## Stäbe und Pfeiler bleiben also senkrecht. Art 5 ist ein Gartenzaun ohne belegte Bauart: Stakete, Spitzlatten, Jägerzaun oder Maschendraht nach
## Los je Grundstück, lange Fronten zerfallen dafür in Stücke um 19 m. Sockel, Pfeiler, Wege, Zaunkarten und die gröbste Strauchstufe liegen in Feldern bis SICHT, weiter
## weg steht kein Zaun. Echte Stäbe, Latten, feine Sträucher und alle Schatten gibt es nur in einem Vorrat, der mit der Kamera mitwandert.

const DIR := "res://assets/stadtteile/gaerten/"
const FELD := 224.0               # Feldgröße der groben Stufe. Jedes Feld kostet je Bauteil ein MultiMesh
const PAUSE_JE := 6                # so viele MultiMeshes füllt der Ladefaden zwischen zwei Pausen (_abgeben)
const HECKENFELD := 128.0
const RASTER := 16.0              # Feldgröße des Vorrats um die Kamera
const RASTER_GRUEN := 8.0         # dasselbe für Sträucher: Ihre feinste Stufe hat 2.200 Dreiecke und ist nur wenige Meter weit zu sehen
const NAH := 44.0                 # so weit reicht der Vorrat mindestens
const SICHT := 150.0
const LANG := 2.6                 # Länge eines Zaunfelds
const HOCH := 4.2                 # dasselbe zwischen den hohen Pfeilern der Reinhold-Becker-Straße 5, aus dem Luftbild
const PFORTE := 1.2
const WEIT := 3.3                 # dasselbe zwischen Sandsteinpfeilern, nach Fotos aus Blasewitz 3 bis 4 m
enum {EISEN = 1, LATTEN = 2, MAUER = 3, HECKE = 4, ZAUN = 5, EINFAHRT = 6}
# Bauteile je Bauart: Namensendung -> [Sockel, eigener Pfosten, Werkstofffarbe HOLZ oder METALL, Pfortenflügel, Höhe, Feldlänge]
# 1 Staketen zwischen Sandsteinpfeilern, 1b Ringfries mit Eisenpfosten, 1c geschwungene Oberkante, 1d Rautengitter, 1e Klinkersockel,
# 1f schlichtes Stabgitter der Reformzeit, 2e Latten auf Steinsockel zwischen Steinpfeilern, 3 Sandsteinmauer, 3b Putzmauer mit vergitterten
# Bögen und Ziegelabdeckung, 3n niedrige Sandsteinmauer, 3m halbhohe. Nur nach Foto: 1g waagerechte Rohre zwischen Sandsteinpfeilern,
# 1h Rundbogengitter zwischen hohen Pfeilern mit dunklem Dach, 2s Latten mit geschwungener Oberkante, 3k Klinkermauer mit Steinabdeckung, 3p glatte Putzmauer, 3v niedrige Putzmauer,
# 3z Putzmauer mit Zinnen, 1i Stabgitter mit breiten Zierstäben, 1p Spitzstäbe ohne Pfosten auf verputztem Sockel
const BAUART := {"1": [true, "1", false, "1", 1.42, WEIT], "1b": [true, "1b", false, "1", 1.40, LANG], "1c": [true, "1c", false, "1", 1.42, WEIT],
	"1d": [true, "1", false, "1", 1.35, WEIT], "1e": [true, "1e", false, "1", 1.42, WEIT], "1f": [true, "1f", false, "1", 1.30, LANG],
	"2": [false, "2", true, "2", 1.10, LANG], "2b": [false, "2", true, "2", 1.12, LANG], "2c": [false, "2", true, "2", 0.98, LANG],
	"2d": [false, "2d", false, "1", 1.25, LANG], "3": [true, "3", false, "1", 1.70, LANG], "3b": [true, "3", false, "1", 1.75, WEIT],
	"2e": [true, "1", true, "2", 1.34, WEIT], "3n": [true, "3n", false, "1", 0.87, LANG],
	"3m": [true, "3m", false, "1", 1.35, LANG], "1g": [true, "1", false, "1", 1.30, WEIT], "2s": [true, "1", true, "2", 1.34, WEIT],
	"3k": [true, "1e", false, "1", 1.55, WEIT], "3p": [true, "3p", false, "1", 1.60, WEIT], "3z": [true, "3p", false, "1", 1.60, WEIT],
	"1h": [true, "1h", false, "1", 1.25, HOCH], "3v": [true, "3v", false, "1", 0.87, WEIT],
	"1i": [true, "1f", false, "1", 1.35, LANG], "1p": [true, "1p", false, "1", 1.60, LANG]}
# Tore einzelner Häuser, nur nach Foto: lichte Weite. bogen: verputzter Torbogen unter gewölbtem Blechdach auf Klinkerfüßen (Frankenstraße 3),
# ziegeldach: Ziegeldach auf Holzstreben über einem hellen Tor mit Spiralen (Goetheallee 49). In den Kartendaten steht hinter Bauart,
# Steinton und Farbe der Name und, wenn das Foto sie zeigt, die Lage der Pforte
const TORE := {"bogen": PFORTE, "ziegeldach": 2.0}
const TOR_OCKER := Color(0.455, 0.290, 0.095)      # wie der Putz des Hauses
const MAUERN := ["3", "3n", "3m", "3k", "3p", "3z", "3v"]      # ohne Gitter
const PARZELLE := 19.0
const GartenLod := preload("res://scripts/garten_lod.gd")
const WEG_LANG := 35.0             # längster Weg von der Pforte zur Tür
const SICHT_HECKE := 250.0
const HECKE_NAH := 60.0           # so weit stehen Heckenpflanzen, dahinter der Körper
const TUERTEILE := ["ufer", "platz", "loschwitzer", "ost"]
const TUEREN := "res://assets/models/blasewitz/%s/tueren.json"      # Haustüren der Hausmodelle: {Kennung: [[x, z, nx, nz], weitere]}

# Albedo des Sandsteins vor der Kruste, linear, von gereinigt bis schwärzlich; der letzte Ton steht für hellen Putz und Kunststein.
# Abgelesen an 24 Fotos aus Blasewitz (Loschwitzer Straße 15 bis 36, Goetheallee 37, Käthe-Kollwitz-Ufer 91), Sättigung zurückgenommen
const STEINE := [Color(0.330, 0.280, 0.205), Color(0.270, 0.232, 0.178), Color(0.215, 0.190, 0.155), Color(0.165, 0.149, 0.127), Color(0.115, 0.105, 0.092), Color(0.360, 0.335, 0.290)]
const METALL := [Color(0.030, 0.034, 0.036), Color(0.030, 0.034, 0.036), Color(0.036, 0.062, 0.046), Color(0.070, 0.074, 0.076), Color(0.085, 0.050, 0.034)]
const PUTZ_WEISS := Color(0.560, 0.545, 0.510)      # weiß verputzte Mauer, nur nach Foto, Steinton 6 in aussehen.json
const METALL_HELL := Color(0.260, 0.268, 0.262)      # hellgrau oder weiß gestrichen, nur nach Foto, Farbe 5 in aussehen.json
const HOLZ := [Color(0.255, 0.165, 0.095), Color(0.175, 0.115, 0.072), Color(0.225, 0.205, 0.178), Color(0.350, 0.332, 0.290), Color(0.092, 0.140, 0.098), Color(0.200, 0.182, 0.155), Color(0.290, 0.190, 0.105)]
const HOLZ_FOTO := [Color(0.500, 0.490, 0.460), Color(0.110, 0.235, 0.225)]      # nur nach Foto, in aussehen.json Farbe 7 weiß und 8 türkis

static var enabled := not OS.has_environment("MAP44_OHNE_VORGARTEN")
static var _netze := {}           # Bauteil -> Mesh
static var _schloss := Mutex.new()

var kartentore: Array = []        # Öffnungen in Zäunen der Karte: [Mitte, Richtung des Zauns, Fußpunkt der Tür]
var _hoehe: Callable              # (x, z) -> Bodenhöhe
var _teile := {}                  # [Bauteil, Feld x, Feld z] -> [[Transform3D], [Color]]
var _gruen := {}                  # [Strauchmodell, Feld x, Feld z] -> [Transform3D]
var _fein := {}                   # Bauteil oder Strauchmodell -> {Rasterfeld: Puffer}
var _vorrat: Array = []           # [Instanz, {Rasterfeld: Puffer}, Zahlen je Stück, Feldgröße, Strauchstufe oder -1]
var _reihe := 0                   # nächster Vorrat, der nach einer Bewegung neu gefüllt wird
var _ort := Vector2(1e9, 0.0)
var _nochmal := 90               # Bilder nach dem ersten Füllen: Was hinter dem Ladebild gefüllt wird, blieb unsichtbar, bis man 4 m weiter war
var _grenzen := Rect2()
var _fest := PackedVector3Array()
var _gefuellt := 0                # MultiMeshes seit Baubeginn, für die Pausen
var _ringe := {}                  # Kennung -> Ecken aller Teile des Hauses, nur während des Baus
var _grund := {}                  # 32-m-Feld -> [[Umriss, Grundriss]]
var _modul := false               # Hecken stehen im eigenen Knoten mit Detailstufen (garten_lod.gd)
var _hecke: Array = []            # Lagen der Heckenpflanzen und der Körper für die Ferne
var _heckenkern: Array = []


static func einbauen(tile: Tile) -> void:
	var pfad := DIR + tile.key + ".json"
	if not enabled or World.quitting or not FileAccess.file_exists(pfad):
		return
	var t0 := Time.get_ticks_msec()
	var g := Vorgarten.new()
	g.name = "Vorgarten"
	tile._mods.append(g)
	var tueren: Array = tile.buildings.get("haustueren") if "haustueren" in tile.buildings else []
	if tile.key in Blasewitz.KACHELN:
		_modelltueren(tueren)
		g.kartentore = load("res://scripts/blasewitz_raum.gd").tueren_frei(tile, tueren)
	g.build(Trachenberge.zuege(JSON.parse_string(FileAccess.get_file_as_string(pfad))), tueren, tile.city["buildings"], tile.terrain.height_at, tile.terrain)
	tueren.clear()                                       # die Türliste braucht danach niemand mehr
	if Time.get_ticks_msec() - t0 > 150: print("Kachel %s: vorgarten %d ms" % [tile.key, Time.get_ticks_msec() - t0])


## Ein Hausmodell kennt seine Tür selbst. Sie geht der Tür vor, die buildings.gd für dasselbe Haus gesetzt hat
static func _modelltueren(tueren: Array) -> void:
	for teil: String in TUERTEILE:
		if not FileAccess.file_exists(TUEREN % teil):
			continue
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(TUEREN % teil))
		if not d is Dictionary:
			continue
		for i in range(tueren.size() - 1, -1, -1):
			if (d as Dictionary).has(tueren[i][0]):
				tueren.remove_at(i)
		for gid: String in d:
			for t: Array in d[gid]:
				tueren.append([gid, Vector3(t[0], 0.0, t[1]), Vector3(t[2], 0.0, t[3]).normalized(), true])


func build(zuege: Array, tueren: Array, haeuser: Array, hoehe: Callable, gelaende: Terrain = null) -> void:
	_hoehe = hoehe
	_modul = _modul or gelaende != null
	var tuer := {}                # Kennung -> [[Fußpunkt, Normale]]
	for t: Array in tueren:
		if not tuer.has(t[0]):
			tuer[t[0]] = []
		(tuer[t[0]] as Array).append([Vector2(t[1].x, t[1].z), Vector2(t[2].x, t[2].z), t.size() > 3])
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
	for gid: String in tuer:
		for t: Array in tuer[gid]:
			if t[2]:
				t[0] = _vor_die_wand(t[0], t[1])
	for gid: String in je:
		_haus(gid, je[gid], tuer.get(gid, []), mitte.get(gid, Vector2.INF))
	for k: Array in kartentore:
		_kartentor(k[0], k[1], k[2])
	_ringe = {}
	_grund = {}
	_ausgeben()
	if not _hecke.is_empty():
		var lod := GartenLod.new()
		lod.feld = HECKENFELD
		add_child(lod)
		lod.stuecke("hecke_a", _hecke, HECKE_NAH, true)
		lod.koerper_ab["hecke_a Körper"] = HECKE_NAH
		lod.fern("hecke_a Körper", _heckenkern, TreeModels.hecken_koerper("hecke_a", true), null, SICHT_HECKE)
		_hecke = []
		_heckenkern = []


func _haus(gid: String, zuege: Array, tueren: Array, mitte: Vector2) -> void:
	var los := absi(hash(gid))
	var linien: Array = []
	for z: Array in zuege:
		if int(z[1]) == EINFAHRT:
			_einfahrt(Vector2(z[4][0], z[4][1]), Vector2(z[4][2], z[4][3]), z[5])
	zuege = zuege.filter(func(z: Array) -> bool: return int(z[1]) != EINFAHRT)
	for z: Array in zuege:
		var p := PackedVector2Array()
		var c: Array = z[4]
		for i in range(0, c.size(), 2):
			p.append(Vector2(c[i], c[i + 1]))
		linien.append(p)
	# Pforten: je Haustür der nächste Punkt der Grenze. Ohne bekannte Tür eine vor der Hausmitte
	var ziele: Array = tueren if not tueren.is_empty() else ([[mitte, Vector2.ZERO]] if mitte.is_finite() else [])
	var auf := {}                 # Nummer des Zugs -> Lagen der Pforten
	for i in linien.size():
		if zuege[i].size() > 5 and zuege[i][5].size() > 4:      # Lage der Pforte nach Foto, sie gilt statt der gesuchten
			auf[i] = [_pforte_nach_foto(gid, linien, i, zuege[i], tueren)]
			ziele = []
	for t: Array in ziele:
		var best := [-1, 0.0, WEG_LANG]
		for i in linien.size():
			var n := _naechste(linien[i], t[0])
			# Weiter als 18 m reicht der Weg nur von der Tür eines Hausmodells zu einem Zaun, dem sie nicht den Rücken kehrt
			var weit := 18.0
			if t.size() > 2 and t[2] and (_punkt(linien[i], n[0]) - t[0]).normalized().dot(t[1]) > -0.2:
				weit = WEG_LANG
			if n[1] < minf(best[2], weit):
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
		_zug(linien[i], int(z[1]), float(z[2]) * 0.1, float(z[3]) * 0.1, los + (0 if z.size() > 5 else i * 977), lagen, z[5] if z.size() > 5 else [])


## Pforte an der Stelle aus dem Foto, der Weg führt zur Tür, wenn er frei ist, sonst ein Stück in den Garten. Gibt die Lage zurück
func _pforte_nach_foto(gid: String, linien: Array, i: int, zug: Array, tueren: Array) -> float:
	var ziel := Vector2(zug[5][4], zug[5][5])
	var p: PackedVector2Array = linien[i]
	var lage := 0.0
	var nah := INF
	var s := 0.0
	for k in p.size() - 1:
		var q := Geometry2D.get_closest_point_to_segment(ziel, p[k], p[k + 1])
		if q.distance_to(ziel) < nah:
			nah = q.distance_to(ziel)
			lage = s + p[k].distance_to(q)
		s += p[k].distance_to(p[k + 1])
	var rest := PackedVector2Array()
	for t: Array in tueren:
		var weg := _fuehrung(gid, linien, [i, lage, _punkt(p, lage).distance_to(t[0])], t[0], t[1])
		if not weg.is_empty() and int(weg[0][0]) == i and absf(float(weg[0][1]) - lage) < 0.1:
			rest = weg[1]
			break
	_weg(p, lage, rest, float(zug[3]) * 0.1)
	return lage


static func _bauart(art: int, los: int) -> String:
	match art:
		EISEN: return ["1", "1", "1b", "1c", "1f"][los / 11 % 5]
		LATTEN: return ["2", "2b"][los / 11 % 2]
		ZAUN: return ["2", "2b", "2b", "2c", "2c", "2d", "2d"][los / 11 % 7]
		MAUER: return "3"
	return ""


## Ein Stück Einfriedung. auf: Lagen der Pforten entlang des Zugs, aufsteigend. schau: [Bauart, Steinton, Farbe], wenn für das Haus festgelegt
func _zug(p: PackedVector2Array, art: int, hecke: float, tief: float, los: int, auf: Array, schau: Array) -> void:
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
		if not schau.is_empty():
			bau = schau[0]
			stein = _steinton(int(schau[1]))
			farbe = _metall(int(schau[2]))
			if BAUART[bau][2]:
				farbe = (HOLZ + HOLZ_FOTO)[int(schau[2]) % (HOLZ.size() + HOLZ_FOTO.size())]
		var von: float = stoss[i]
		var bis: float = stoss[i + 1]
		var h := hecke
		if hecke > 0.0 and art == HECKE:                       # jedes Grundstück schneidet anders, dazwischen bleibt eine Fuge
			h = hecke * lerpf(0.84, 1.12, fposmod(l * 0.137, 1.0))
			if i > 0:
				von += lerpf(0.15, 0.55, fposmod(l * 0.311, 1.0))
		_parzelle(p, von, bis, art, bau, h, tief, stein, farbe, auf, String(schau[3]) if schau.size() > 3 else "")


func _parzelle(p: PackedVector2Array, von: float, bis: float, art: int, bau: String, hecke: float, tief: float, stein: Color, farbe: Color, auf: Array, tor := "") -> void:
	var s := 0.0
	var halb: float = float(TORE.get(tor, PFORTE)) * 0.5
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
			stuecke.append([x, o - s - halb])
			x = o - s + halb
			_pforte(a + d * (o - s), d, bau, stein, farbe, tor)
		stuecke.append([x, ende])
		for q: Array in stuecke:
			var x0: float = q[0]
			var x1: float = q[1]
			if x1 - x0 < 0.15:
				continue
			if bau != "":
				var n := maxi(1, roundi((x1 - x0) / float(BAUART[bau][5])))
				for i in n:
					_feld(a + d * lerpf(x0, x1, float(i) / n), a + d * lerpf(x0, x1, float(i + 1) / n), bau, stein, farbe)
				_setze("pfosten_" + BAUART[bau][1], a + d * x1, d, _pfostenton(bau, stein, farbe))
			if hecke > 0.0:
				_heckenzeile(a + d * x0, a + d * x1, hecke, 0.42 if art == HECKE else 0.8)
			elif tief > 3.2:
				_straeucher(a + d * x0, a + d * x1, tief)
			_sperre(a + d * x0, a + d * x1, hecke if art == HECKE else float(BAUART[bau][4]))
		s += l


static func _steinton(nr: int) -> Color:
	return PUTZ_WEISS if nr == STEINE.size() else STEINE[nr % STEINE.size()]


static func _metall(nr: int) -> Color:
	return METALL_HELL if nr == METALL.size() else METALL[nr % METALL.size()]


static func _pfostenton(bau: String, stein: Color, farbe: Color) -> Color:
	return stein if BAUART[bau][0] and bau not in ["1b", "1f", "1i"] else farbe      # dort sind die Pfosten aus Eisen


func _feld(a: Vector2, b: Vector2, bau: String, stein: Color, farbe: Color) -> void:
	var ya: float = _hoehe.call(a.x, a.y)
	var yb: float = _hoehe.call(b.x, b.y)
	var m := (a + b) * 0.5
	var t := (b - a).normalized()
	var xf := Transform3D(Basis(Vector3(b.x - a.x, yb - ya, b.y - a.y), Vector3.UP, Vector3(-t.y, 0.0, t.x)), Vector3(m.x, (ya + yb) * 0.5, m.y))
	var alt := lerpf(0.80, 1.10, TreeModels.hash01(m.x * 1.7, m.y))      # jedes Feld verwittert etwas anders
	if BAUART[bau][0]:
		_lege("sockel_" + bau, xf, _ton(stein, lerpf(1.0, alt, 0.5)))
		if bau == "1c":
			_merke("kugel", Transform3D(Basis.IDENTITY, Vector3(a.x, ya, a.y)), _ton(stein, lerpf(1.0, alt, 0.5)))
	if bau not in MAUERN:
		_lege("gitter_" + bau, xf, _ton(farbe, alt))


static func _ton(c: Color, f: float) -> Color:
	return Color(c.r * f, c.g * f, c.b * f)


func _setze(teil: String, p: Vector2, t: Vector2, farbe: Color) -> void:
	var xf := Transform3D(Basis(Vector3(t.x, 0.0, t.y), Vector3.UP, Vector3(-t.y, 0.0, t.x)), Vector3(p.x, _hoehe.call(p.x, p.y), p.y))
	_lege(teil, xf, farbe)
	if teil == "pfosten_1c":
		_merke("kugel", xf, farbe)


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


func _pforte(p: Vector2, t: Vector2, bau: String, stein: Color, farbe: Color, tor := "") -> void:
	## Pforte zwischen zwei Pfosten, verschieden weit offen. Der Flügel schlägt nach innen, links von der Laufrichtung liegt der Garten
	if bau == "":
		return
	if tor == "ziegeldach":                    # zwei Flügel, der linke steht offen
		_setze("pfosten_tor_ziegeldach", p, t, stein)
		var offen := t.rotated(-1.30)
		_setze("fluegel_spirale", p - t * 0.98 + offen * 0.5, offen, METALL_HELL)
		_setze("fluegel_spirale", p + t * 0.5, -t, METALL_HELL)
		_sperre(p, p + t, 1.7)
		return
	if tor == "bogen":
		_setze("pfosten_tor_bogen", p, t, TOR_OCKER)
	var a := p - t * PFORTE * 0.5
	_setze("pfosten_" + BAUART[bau][1], a, t, _pfostenton(bau, stein, farbe))
	var w := t.rotated(-lerpf(0.75, 1.40, TreeModels.hash01(p.x, p.y)))
	var m := a + t * 0.10 + w * 0.5
	_setze("fluegel_" + BAUART[bau][3], m, w, farbe)


## Pforte und Weg an einem Zaun der Karte, der ein dunkles Stabgitter ohne Pfeiler ist. Der Garten liegt auf der Seite der Tür
func _kartentor(p: Vector2, t: Vector2, tuer: Vector2) -> void:
	if t.orthogonal().dot(tuer - p) < 0.0:
		t = -t
	_pforte(p, t, "1f", STEINE[0], METALL[0])
	_setze("pfosten_1f", p + t * PFORTE * 0.5, t, METALL[0])
	var n := maxi(1, ceili(p.distance_to(tuer) / 1.2))
	for j in n:
		_feld_weg(p.lerp(tuer, float(j) / n), p.lerp(tuer, float(j + 1) / n))


## Einfahrt: zwei Torflügel an den Pfeilern der anschließenden Züge, nach innen aufgeschlagen. Der Garten liegt links von a nach b
func _einfahrt(a: Vector2, b: Vector2, schau: Array) -> void:
	var bau: String = schau[0] if BAUART.has(schau[0]) else "1"
	var stein: Color = _steinton(int(schau[1]))
	var farbe: Color = _metall(int(schau[2]))
	var t := (b - a).normalized()
	var breit := a.distance_to(b) * 0.5 - 0.22
	_setze("pfosten_" + BAUART[bau][1], a, t, _pfostenton(bau, stein, farbe))
	for seite: float in [1.0, -1.0]:
		var fuss := a if seite > 0.0 else b
		var w := (t * seite).rotated(-seite * lerpf(1.25, 1.65, TreeModels.hash01(fuss.x, fuss.y)))
		var m := fuss + t * seite * 0.2 + w * breit * 0.5
		var xf := Transform3D(Basis(Vector3(w.x, 0.0, w.y) * breit, Vector3.UP, Vector3(-w.y, 0.0, w.x)), Vector3(m.x, float(_hoehe.call(m.x, m.y)), m.y))
		_lege("fluegel_tor", xf, farbe)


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


## Die Tür eines Hausmodells kann in einer Nische oder unter einem Vorbau liegen, also innerhalb des Grundrisses aus der Karte. Der Weg
## beginnt dann an dessen Kante, höchstens 3 m davor
func _vor_die_wand(p: Vector2, norm: Vector2) -> Vector2:
	var umrisse: Array = _grund.get(Vector2i(floori(p.x / 32.0), floori(p.y / 32.0)), [])
	for i in 13:
		var q := p + norm * i * 0.25
		if not umrisse.any(func(e: Array) -> bool: return Geometry2D.is_point_in_polygon(q, e[1])):
			return q
	return p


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
	var gut := [-1, 0.0, WEG_LANG]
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
	for i in n:
		var p := a + t * (i + 0.5) * l / n + innen
		var r := TreeModels.hash01(p.x, p.y)
		if fposmod(r * 31.0, 1.0) < 0.03 and n > 4:      # eingegangene Pflanze
			continue
		var bs := Basis(Vector3.UP, atan2(-t.y, t.x) + (PI if r > 0.5 else 0.0)) * Basis.from_scale(Vector3(l / n * 1.06, h * lerpf(0.90, 1.09, r), lerpf(0.72, 1.05, fposmod(r * 7.3, 1.0))))
		var xf := Transform3D(bs, Vector3(p.x, float(_hoehe.call(p.x, p.y)) - 0.05, p.y))
		if _modul:
			_hecke.append(xf)
		else:
			_pflanze("hecke_a", xf)
	if _modul:
		var u := a + innen
		var v := b + innen
		var ya: float = _hoehe.call(u.x, u.y) - 0.05
		var yb: float = _hoehe.call(v.x, v.y) - 0.05
		_heckenkern.append(Transform3D(Basis(Vector3(v.x - u.x, yb - ya, v.y - u.y), Vector3(0.0, h * 1.42, 0.0), Vector3(-t.y, 0.0, t.x)), Vector3((u.x + v.x) * 0.5, (ya + yb) * 0.5, (u.y + v.y) * 0.5)))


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
		_abgeben(mi.multimesh, xfs, _teile[k][1])
		mi.visibility_range_end = SICHT + RenderUtil.half_extent(xfs)
		add_child(mi)
	_teile.clear()
	for k: Array in _gruen:
		var stufen := TreeModels.raw_lods(k[0])
		if stufen.size() < 3:
			continue
		var mi := _instanz(stufen[2], false)
		mi.material_override = TreeModels.shrub_material(2)
		_abgeben(mi.multimesh, _gruen[k])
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


## Wie RenderUtil.fill_multimesh, aber mit einer Pause für mehrere Netze. Eine Pause von 350 µs dauert auf macOS rund 2,8 ms, bei 700 bis 830
## kleinen Netzen je Kachel waren das über 2 s. Mit einer je sechs bleiben die Bildabstände im Hauptfaden gleich (gemessen höchstens 16 ms)
func _abgeben(mm: MultiMesh, xfs: Array, farben: Array = []) -> void:
	_gefuellt += 1
	if _gefuellt % PAUSE_JE == 0 and OS.get_thread_caller_id() != OS.get_main_thread_id():
		OS.delay_usec(350)
	mm.instance_count = xfs.size()
	mm.buffer = RenderUtil.puffer(xfs, Transform3D.IDENTITY, mm.use_colors, farben, false, [])
	Ladetakt.viele(mm)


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
	elif _nochmal > 0 and _reihe >= _vorrat.size() and _ort.x < 1e8:
		_nochmal -= 1
		if _nochmal == 0:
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
	Ladetakt.viele(mm)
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


## Sandstein mit Kruste. textur und mittel (deren mittlere Albedo, linear) tauschen das Korn, eigen legt den Ton fest
## Das Korn stammt aus der fleckigen Betontextur: Der Satz sandstone zeigt Bruchsteinmauerwerk, die Sockel hier sind glatte Werksteine
static func _stein(textur := "concrete", mittel := Vector3(0.120, 0.109, 0.100), eigen := Vector3(-1, -1, -1), kachel := Vector2(0.5, 0.5), kruste := 1.0, hub := 1.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/vorgarten_stein.gdshader")
	m.set_shader_parameter("albedo_tex", TexLib.texture(textur, "albedo"))
	m.set_shader_parameter("normal_tex", TexLib.texture(textur, "normal"))
	m.set_shader_parameter("mittel", mittel)
	m.set_shader_parameter("eigen", eigen)
	m.set_shader_parameter("kachel", kachel)
	m.set_shader_parameter("kruste", kruste)
	m.set_shader_parameter("hub", hub)
	m.set_shader_parameter("fugen", 1.0 if eigen.x < 0.0 else 0.0)
	m.set_shader_parameter("bunt", 0.4 if eigen.x < 0.0 else 0.85)
	return m


## Zaunfeld als halb durchsichtige Karte: Die verkleinerten Stufen mitteln Stab und Lücke, so flimmert in der Ferne nichts.
## muster(Länge ab Feldanfang in m, Höhe in m) -> bool
static func _karte(y0: float, y1: float, muster: Callable, lang := LANG) -> StandardMaterial3D:
	var img := Image.create(256, 64, true, Image.FORMAT_RGBA8)
	img.fill(Color(1, 1, 1, 0))
	for x in 256:
		for y in 64:
			if muster.call((x + 0.5) / 256.0 * lang, lerpf(y1, y0, (y + 0.5) / 64.0)):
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
static func _reihe_aus(zahl: int, breite: float, holme: Array, lang := LANG) -> Callable:
	return func(x: float, h: float) -> bool:
		return absf(fposmod(x / lang * zahl, 1.0) - 0.5) * lang / zahl < breite * 0.5 or holme.any(func(q: float) -> bool: return absf(h - q) < 0.022)


static func _baukasten() -> void:
	var stein := _stein()
	var eisen := _stoff("", 0.55, 0.35)
	var holz := _stoff("", 0.85)
	var platte := _stoff("sidewalk", 0.9)
	var f := 1.0 / LANG
	var w := 1.0 / WEIT
	# Sockel mit Abdeckplatte, am Feldanfang ein Pfeiler: 1 schlicht mit flacher Spitze, 1c mit Kopfplatte und Kugel
	var s := Netz.new()
	s.sockel(0.40, 0.26, w)
	s.schaft(-0.5, 0.29 * w, 0.29, 1.56)
	_netze["sockel_1_fern"] = s.fertig(stein)
	_netze["sockel_1d_fern"] = _netze["sockel_1_fern"]
	s = Netz.new()
	s.schaft(0.0, 0.29, 0.29, 1.56)
	_netze["pfosten_1_fern"] = s.fertig(stein)
	s = Netz.new()
	s.sockel(0.46, 0.30, w)
	s.pfeiler(-0.5, 0.36 * w, 0.36, 1.62)
	s.kugel(-0.5, 1.80, 0.13, w)
	_netze["sockel_1c_fern"] = s.fertig(stein)
	s = Netz.new()
	s.pfeiler(0.0, 0.36, 0.36, 1.62)
	s.kugel(0.0, 1.80, 0.13, 1.0)
	_netze["pfosten_1c_fern"] = s.fertig(stein)
	s = Netz.new()                             # aus der Nähe umschließt eine feine Kugel die eckige
	s.kugel(0.0, 1.80, 0.132, 1.0, 20, 12)
	var glatt := _stein()
	glatt.set_shader_parameter("fugen", 0.0)
	_netze["kugel_nah"] = s.fertig(glatt)
	# Klinkersockel und Klinkerpfeiler, Abdeckung und Köpfe aus Sandstein
	var klinker := _stein("brick", Vector3(0.256, 0.170, 0.107), Vector3(0.205, 0.092, 0.058), Vector2(0.5, 0.85), 0.55, 0.2)
	s = Netz.new()
	s.kasten(Vector3(0, 0.12, 0), Vector3(1.0, 0.72, 0.25))
	s.kasten(Vector3(-0.5, 0.70, 0), Vector3(0.38 * w, 1.64, 0.38))
	var k := Netz.new()
	k.kasten(Vector3(0, 0.51, 0), Vector3(1.0, 0.07, 0.32))
	k.pfeiler(-0.5, 0.38 * w, 0.38, 1.62, 1.50)
	_netze["sockel_1e_fern"] = k.fertig(stein, s.fertig(klinker))
	s = Netz.new()
	s.kasten(Vector3(0, 0.70, 0), Vector3(0.38, 1.64, 0.38))
	k = Netz.new()
	k.pfeiler(0.0, 0.38, 0.38, 1.62, 1.50)
	_netze["pfosten_1e_fern"] = k.fertig(stein, s.fertig(klinker))
	# Putzmauer mit Bogenfenster und Ziegelabdeckung (Käthe-Kollwitz-Ufer 76, nach Foto): Brüstung, zwei Seiten, Sturz mit gebrochenen Ecken
	s = Netz.new()
	s.kasten(Vector3(0, 0.24, 0), Vector3(1.0, 0.88, 0.30))
	for q: float in [-1.0, 1.0]:
		s.kasten(Vector3(q * 0.40, 1.03, 0), Vector3(0.20, 0.70, 0.30))
		s.kasten(Vector3(q * 0.265, 1.26, 0), Vector3(0.07, 0.24, 0.299))
		s.kasten(Vector3(q * 0.19, 1.33, 0), Vector3(0.08, 0.10, 0.298))
	s.kasten(Vector3(0, 1.44, 0), Vector3(1.0, 0.14, 0.30))
	k = Netz.new()
	k.dach(1.50, 0.44, 0.16)
	_netze["sockel_3b_fern"] = k.fertig(_stein("roof_tiles", Vector3(0.30, 0.13, 0.08), Vector3(0.26, 0.095, 0.055), Vector2(0.5, 0.5), 0.35, 0.4), s.fertig(_stein("plaster_a", Vector3(0.695, 0.67, 0.646), Vector3(0.52, 0.49, 0.42), Vector2(0.5, 0.5), 0.22, 3.0)))
	_netze["sockel_3b_nah"] = _netze["sockel_3b_fern"]
	# Mauer mit Abdeckung
	s = Netz.new()
	s.kasten(Vector3(0, 0.72, 0), Vector3(1.0, 1.84, 0.30))
	s.kasten(Vector3(0, 1.68, 0), Vector3(1.0, 0.09, 0.40))
	_netze["sockel_3_fern"] = s.fertig(stein)
	s = Netz.new()
	s.pfeiler(0.0, 0.42, 0.42, 1.92)
	_netze["pfosten_3_fern"] = s.fertig(stein)
	s = Netz.new()
	s.kasten(Vector3(0, 0.29, 0), Vector3(1.0, 0.98, 0.32))
	s.kasten(Vector3(0, 0.82, 0), Vector3(1.0, 0.09, 0.40))
	_netze["sockel_3n_fern"] = s.fertig(stein)
	s = Netz.new()
	s.pfeiler(0.0, 0.42, 0.42, 1.00)
	_netze["pfosten_3n_fern"] = s.fertig(stein)
	s = Netz.new()
	s.kasten(Vector3(0, 0.53, 0), Vector3(1.0, 1.46, 0.32))
	s.kasten(Vector3(0, 1.30, 0), Vector3(1.0, 0.09, 0.40))
	var hell := _stein("concrete", Vector3(0.120, 0.109, 0.100), Vector3(-1, -1, -1), Vector2(0.5, 0.5), 0.35)      # kaum Kruste
	_netze["sockel_3m_fern"] = s.fertig(hell)
	s = Netz.new()
	s.pfeiler(0.0, 0.42, 0.42, 1.48)
	_netze["pfosten_3m_fern"] = s.fertig(hell)
	# Klinkermauer zwischen Klinkerpfeilern, Abdeckung aus Sandstein
	s = Netz.new()
	s.kasten(Vector3(0, 0.63, 0), Vector3(1.0, 1.74, 0.26))
	s.kasten(Vector3(-0.5, 0.70, 0), Vector3(0.38 * w, 1.64, 0.38))
	k = Netz.new()
	k.kasten(Vector3(0, 1.53, 0), Vector3(1.0, 0.07, 0.34))
	k.pfeiler(-0.5, 0.38 * w, 0.38, 1.70, 1.50)
	_netze["sockel_3k_fern"] = k.fertig(stein, s.fertig(klinker))
	# Glatte Putzmauer, die Stöße deckt ein bündiges Stück. Mit Zinnen: drei je Feld
	var putz := _stein("plaster_a", Vector3(0.695, 0.67, 0.646), Vector3(-1, -1, -1), Vector2(0.5, 0.5), 0.22, 3.0)
	putz.set_shader_parameter("fugen", 0.0)
	s = Netz.new()
	s.kasten(Vector3(0, 0.66, 0), Vector3(1.0, 1.80, 0.28))
	s.kasten(Vector3(0, 1.58, 0), Vector3(1.0, 0.06, 0.34))
	_netze["sockel_3p_fern"] = s.fertig(putz)
	s = Netz.new()
	s.kasten(Vector3(0, 0.66, 0), Vector3(0.28, 1.80, 0.28))
	s.kasten(Vector3(0, 1.58, 0), Vector3(0.34, 0.06, 0.34))
	_netze["pfosten_3p_fern"] = s.fertig(putz)
	s = Netz.new()
	s.kasten(Vector3(0, 0.29, 0), Vector3(1.0, 1.06, 0.28))
	s.kasten(Vector3(0, 0.84, 0), Vector3(1.0, 0.06, 0.34))
	_netze["sockel_3v_fern"] = s.fertig(putz)
	s = Netz.new()
	s.kasten(Vector3(0, 0.29, 0), Vector3(0.28, 1.06, 0.28))
	s.kasten(Vector3(0, 0.84, 0), Vector3(0.34, 0.06, 0.34))
	_netze["pfosten_3v_fern"] = s.fertig(putz)
	s = Netz.new()
	s.kasten(Vector3(0, 0.52, 0), Vector3(1.0, 1.52, 0.28))
	for i in 3:
		s.kasten(Vector3((i + 0.5) / 3.0 - 0.5, 1.45, 0), Vector3(0.55 * w, 0.34, 0.28))
	_netze["sockel_3z_fern"] = s.fertig(putz)
	for teil: String in ["sockel_2e", "sockel_2s", "sockel_1g"]:
		_netze[teil + "_fern"] = _netze["sockel_1_fern"]
	s = Netz.new()
	s.kasten(Vector3(0, 0.50, 0), Vector3(0.11, 1.22, 0.11))
	_netze["pfosten_2_fern"] = s.fertig(holz)
	s = Netz.new()
	s.kasten(Vector3(0, -0.03, 0), Vector3(1.0, 0.13, 1.15))
	_netze["weg_fern"] = s.fertig(platte)
	for teil: String in ["sockel_1", "pfosten_1", "sockel_1c", "pfosten_1c", "sockel_1d", "sockel_1e", "pfosten_1e", "sockel_3", "pfosten_3", "sockel_3n", "pfosten_3n", "sockel_2e",
			"pfosten_2", "sockel_3m", "pfosten_3m", "sockel_3k", "sockel_3p", "pfosten_3p", "sockel_3v", "pfosten_3v", "sockel_3z", "sockel_2s", "sockel_1g"]:      # für den Schatten im Nahbereich
		_netze[teil + "_nah"] = _netze[teil + "_fern"]
	# Staketengitter: 24 Stäbe mit Spitze, zwei Holme
	var g := Netz.new()
	for i in 24:
		g.stab((i + 1.0) / 25.0 - 0.5, 0.42, 1.36, 0.017 * w, 0.017, 0.07)
	for y: float in [0.54, 1.22]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.034, 0.014))
	_netze["gitter_1_nah"] = g.fertig(eisen)
	_netze["gitter_1e_nah"] = _netze["gitter_1_nah"]
	g = Netz.new()
	g.karte(0.42, 1.42)
	_netze["gitter_1_fern"] = g.fertig(_karte(0.42, 1.42, _reihe_aus(25, 0.02, [0.54, 1.22], WEIT)))
	_netze["gitter_1e_fern"] = _netze["gitter_1_fern"]
	# Geschwungene Oberkante: in der Feldmitte 20 cm tiefer als am Pfeiler, unten ein Fries aus Ringen (Käthe-Kollwitz-Ufer 82 und 91)
	g = Netz.new()
	var bogen := func(x: float) -> float: return 1.20 + 0.80 * x * x      # x von -0,5 bis 0,5
	for i in 24:
		var x := (i + 1.0) / 25.0 - 0.5
		g.stab(x, 0.48, bogen.call(x) + (0.10 if i % 2 == 0 else 0.02), 0.017 * w, 0.017, 0.07)
	for y: float in [0.56, 0.74]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.030, 0.014))
	for i in 10:
		var x0 := i / 10.0 - 0.5
		g.holm(Vector3(x0, bogen.call(x0) - 0.06, 0), Vector3(x0 + 0.1, bogen.call(x0 + 0.1) - 0.06, 0), 0.036, 0.016)
	for i in 25:
		g.ring(Vector3((i + 0.5) / 25.0 - 0.5, 0.65, 0.0), 0.062, 0.012, w)
	_netze["gitter_1c_nah"] = g.fertig(eisen)
	g = Netz.new()
	g.karte(0.48, 1.52)
	_netze["gitter_1c_fern"] = g.fertig(_karte(0.48, 1.52, func(x: float, h: float) -> bool:
		var oben: float = bogen.call(x * w - 0.5)
		return (absf(fposmod(x * w * 25.0, 1.0) - 0.5) > 0.42 and h < oben + 0.10) or absf(h - 0.56) < 0.02 or absf(h - 0.74) < 0.02 or absf(h - oben + 0.06) < 0.022, WEIT))
	# Rundbögen unter rundem Handlauf auf kniehohem Sockel (Reinhold-Becker-Straße 5, nach Foto). Die Pfeiler laufen unten geschweift in den
	# Sockel aus und tragen ein dunkles Dach. Von weitem genügt das Staketengitter
	var hoch := 1.0 / HOCH
	var dunkel := _stein("concrete", Vector3(0.120, 0.109, 0.100), Vector3(0.050, 0.047, 0.044), Vector2(0.5, 0.5), 0.3)
	s = Netz.new()
	s.sockel(0.46, 0.30, hoch)
	s.kasten(Vector3(-0.5, 0.88, 0), Vector3(0.60 * hoch, 2.00, 0.60))
	for q: float in [1.0, -1.0]:
		s.schweif(-0.5 * q, 0.30 * q, 0.42 * q, 0.44, 1.05, 0.13, hoch)
	k = Netz.new()
	k.kasten(Vector3(-0.5, 1.90, 0), Vector3(0.74 * hoch, 0.07, 0.74))
	k.spitze(-0.5, 1.935, 0.37 * hoch, 0.37, 0.22)
	_netze["sockel_1h_fern"] = k.fertig(dunkel, s.fertig(stein))
	s = Netz.new()
	s.kasten(Vector3(0, 0.88, 0), Vector3(0.60, 2.00, 0.60))
	k = Netz.new()
	k.kasten(Vector3(0, 1.90, 0), Vector3(0.74, 0.07, 0.74))
	k.spitze(0.0, 1.935, 0.37, 0.37, 0.22)
	_netze["pfosten_1h_fern"] = k.fertig(dunkel, s.fertig(stein))
	for teil: String in ["sockel_1h", "pfosten_1h"]:
		_netze[teil + "_nah"] = _netze[teil + "_fern"]
	g = Netz.new()
	var teilung := (1.0 - 0.60 * hoch) / 18.0
	for i in 19:
		g.kasten(Vector3(0.30 * hoch - 0.5 + i * teilung, 0.77, 0), Vector3(0.018 * hoch, 0.66, 0.018))
	for i in 18:
		g.ring(Vector3(0.30 * hoch - 0.5 + (i + 0.5) * teilung, 1.10, 0), 0.100, 0.014, hoch, 0.5)
	g.kasten(Vector3(0, 0.55, 0), Vector3(1.0, 0.030, 0.016))
	g.rohr(1.225, 0.026)
	_netze["gitter_1h_nah"] = g.fertig(eisen)
	_netze["gitter_1h_fern"] = _netze["gitter_1_fern"]
	# Rautengitter aus Flacheisen (Tolkewitzer Straße 50)
	g = Netz.new()
	var raute := WEIT / 18.0
	for i in range(-6, 19):
		for q: float in [-1.0, 1.0]:
			var x0 := i * raute                                # Fuß des Stabs, 0,84 m höher um 0,84 / 0,80 Rauten weiter
			var a0 := clampf(-x0 / 1.0, 0.0, 1.0)
			var a1 := clampf((WEIT - x0) / 1.0, 0.0, 1.0)
			if a1 - a0 < 0.05:
				continue
			var p := Vector3((x0 + a0) * w - 0.5, lerpf(0.44, 1.28, a0), 0.0)
			var e := Vector3((x0 + a1) * w - 0.5, lerpf(0.44, 1.28, a1), 0.0)
			g.schraege(Vector3(p.x * q, p.y, 0), Vector3(e.x * q, e.y, 0), 0.020, 0.005 * q, 0.008, w, 1.0)
	for y: float in [0.45, 1.29]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.040, 0.026))
	_netze["gitter_1d_nah"] = g.fertig(eisen)
	g = Netz.new()
	g.karte(0.42, 1.32)
	_netze["gitter_1d_fern"] = g.fertig(_karte(0.42, 1.32, func(x: float, h: float) -> bool:
		var q := (h - 0.44) / 0.84
		return absf(fposmod((x - q) / raute + 0.5, 1.0) - 0.5) * raute < 0.013 or absf(fposmod((WEIT - x - q) / raute + 0.5, 1.0) - 0.5) * raute < 0.013 or absf(h - 0.45) < 0.022 or absf(h - 1.29) < 0.022, WEIT))
	# Gitter im Mauerbogen
	g = Netz.new()
	for i in 9:
		g.stab((i + 0.5) / 9.0 * 0.6 - 0.3, 0.66, 1.36, 0.016 * w, 0.016, 0.01)
	g.kasten(Vector3(0, 0.98, 0), Vector3(0.6, 0.026, 0.012))
	_netze["gitter_3b_nah"] = g.fertig(eisen)
	g = Netz.new()
	g.karte(0.66, 1.38)
	_netze["gitter_3b_fern"] = g.fertig(_karte(0.66, 1.38, func(x: float, h: float) -> bool:
		return absf(x * w - 0.5) < 0.3 and (absf(fposmod((x * w - 0.2) / 0.6 * 9.0, 1.0) - 0.5) < 0.05 or absf(h - 0.98) < 0.016), WEIT))
	# Schlichtes Stabgitter: gerade Oberkante zwischen Eisenpfosten auf niedrigem Sockel
	s = Netz.new()
	s.kasten(Vector3(0, 0.02, 0), Vector3(1.0, 0.50, 0.22))
	_netze["sockel_1f_fern"] = s.fertig(stein)
	s = Netz.new()
	s.kasten(Vector3(0, 0.78, 0), Vector3(0.05, 1.10, 0.05))
	_netze["pfosten_1f_fern"] = s.fertig(eisen)
	g = Netz.new()
	for i in 20:
		g.kasten(Vector3((i + 0.5) / 20.0 - 0.5, 0.80, 0), Vector3(0.014 * f, 0.92, 0.014))
	for y: float in [0.36, 1.27]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.028, 0.030))
	g.kasten(Vector3(-0.5, 0.78, 0), Vector3(0.05 * f, 1.10, 0.05))
	_netze["gitter_1f_nah"] = g.fertig(eisen)
	g = Netz.new()
	g.karte(0.34, 1.30)
	_netze["gitter_1f_fern"] = g.fertig(_karte(0.34, 1.30, _reihe_aus(20, 0.018, [0.36, 1.27])))
	for teil: String in ["sockel_1f", "pfosten_1f"]:
		_netze[teil + "_nah"] = _netze[teil + "_fern"]
	# Dasselbe mit zwei breiten Zierstäben je Feld, oben rund mit Auge (Frankenstraße 3, nach Foto)
	_netze["sockel_1i_fern"] = _netze["sockel_1f_fern"]
	_netze["sockel_1i_nah"] = _netze["sockel_1f_fern"]
	g = Netz.new()
	for i in 20:
		g.kasten(Vector3((i + 0.5) / 20.0 - 0.5, 0.80, 0), Vector3(0.014 * f, 0.92, 0.014))
	for y: float in [0.36, 1.20]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.028, 0.030))
	for x: float in [-0.5, 0.0]:
		g.kasten(Vector3(x, 0.77, 0), Vector3(0.12 * f, 1.08, 0.022))
		g.ring(Vector3(x, 1.36, 0.0), 0.065, 0.032, f)
	_netze["gitter_1i_nah"] = g.fertig(eisen)
	g = Netz.new()
	g.karte(0.34, 1.43)
	_netze["gitter_1i_fern"] = g.fertig(_karte(0.34, 1.43, func(x: float, h: float) -> bool:
		return absf(fposmod(x / LANG * 2.0 + 0.5, 1.0) - 0.5) * LANG * 0.5 < 0.06 or h < 1.27 and absf(fposmod(x / LANG * 20.0, 1.0) - 0.5) * LANG / 20.0 < 0.009 or absf(h - 0.36) < 0.022 or absf(h - 1.20) < 0.022))
	# Spitzstäbe ohne Pfosten auf verputztem Sockel mit Abdeckplatte, an Pforte und Ende ein verputzter Pfeiler (Mendelssohnallee 26, nach Foto)
	s = Netz.new()
	s.kasten(Vector3(0, 0.12, 0), Vector3(1.0, 0.72, 0.26))
	s.kasten(Vector3(0, 0.51, 0), Vector3(1.0, 0.06, 0.34))
	_netze["sockel_1p_fern"] = s.fertig(putz)
	s = Netz.new()
	s.kasten(Vector3(0, 0.72, 0), Vector3(0.36, 1.92, 0.36))
	s.kasten(Vector3(0, 1.71, 0), Vector3(0.44, 0.06, 0.44))
	_netze["pfosten_1p_fern"] = s.fertig(putz)
	g = Netz.new()
	for i in 20:
		g.stab((i + 0.5) / 20.0 - 0.5, 0.54, 1.56, 0.018 * f, 0.018, 0.09)
	for y: float in [0.66, 1.42]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.034, 0.014))
	_netze["gitter_1p_nah"] = g.fertig(eisen)
	g = Netz.new()
	g.karte(0.54, 1.64)
	_netze["gitter_1p_fern"] = g.fertig(_karte(0.54, 1.64, _reihe_aus(20, 0.02, [0.66, 1.42])))
	for teil: String in ["sockel_1p", "pfosten_1p"]:
		_netze[teil + "_nah"] = _netze[teil + "_fern"]
	_tore(putz, klinker, stein)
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
	# Latten auf Sockel zwischen Steinpfeilern
	g = Netz.new()
	for i in 25:
		g.latte((i + 0.5) / 25.0 - 0.5 + 0.004 * w * sin(i * 5.1), 0.46, 1.34 + 0.012 * sin(i * 2.4), 0.085 * w, 0.022, 0.035, 0.0, _brett(i))
	for y: float in [0.62, 1.18]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.08, 0.045))
	_netze["gitter_2e_nah"] = g.fertig(holz)
	g = Netz.new()
	g.karte(0.46, 1.34)
	_netze["gitter_2e_fern"] = g.fertig(_karte(0.46, 1.34, _reihe_aus(25, 0.085, [0.62, 1.18], WEIT), WEIT))
	# dieselben Latten, in der Feldmitte 20 cm kürzer als am Pfeiler
	g = Netz.new()
	var schwung := func(x: float) -> float: return 1.16 + 0.80 * x * x      # x von -0,5 bis 0,5
	for i in 25:
		var x := (i + 0.5) / 25.0 - 0.5
		g.latte(x + 0.004 * w * sin(i * 5.1), 0.46, schwung.call(x), 0.085 * w, 0.022, 0.035, 0.0, _brett(i))
	for y: float in [0.62, 1.04]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.08, 0.045))
	_netze["gitter_2s_nah"] = g.fertig(holz)
	g = Netz.new()
	g.karte(0.46, 1.36)
	_netze["gitter_2s_fern"] = g.fertig(_karte(0.46, 1.36, func(x: float, h: float) -> bool:
		return absf(h - 0.62) < 0.04 or absf(h - 1.04) < 0.04 or absf(fposmod(x * w * 25.0, 1.0) - 0.5) * WEIT / 25.0 < 0.0425 and h < schwung.call(x * w - 0.5), WEIT))
	# Vier waagerechte Rohre
	g = Netz.new()
	for y: float in [0.56, 0.78, 1.00, 1.22]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.045, 0.045))
	_netze["gitter_1g_nah"] = g.fertig(eisen)
	g = Netz.new()
	g.karte(0.50, 1.28)
	_netze["gitter_1g_fern"] = g.fertig(_karte(0.50, 1.28, func(_x: float, h: float) -> bool: return absf(fposmod(h - 0.56 + 0.11, 0.22) - 0.11) < 0.0225, WEIT))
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
	# Torflügel einer Einfahrt, um 1,8 m breit
	g = Netz.new()
	for i in 14:
		g.stab((i + 0.5) / 14.0 - 0.5, 0.10, 1.40, 0.010, 0.017, 0.07)
	for y: float in [0.16, 0.56, 1.26]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.040, 0.022))
	_netze["fluegel_tor_nah"] = g.fertig(eisen)
	g = Netz.new()
	for i in 8:
		g.kasten(Vector3((i + 0.5) / 8.0 - 0.5, 0.60, 0.03), Vector3(0.075, 0.96, 0.022))
	for y: float in [0.32, 0.88]:
		g.kasten(Vector3(0, y, 0), Vector3(1.0, 0.08, 0.04))
	_netze["fluegel_2_nah"] = g.fertig(holz)


## Jedes Brett ist etwas anders verwittert
## Torhäuser: x entlang der Grenze, die lichte Öffnung liegt um 0 (TORE)
static func _tore(putz: Material, klinker: Material, stein: Material) -> void:
	var fest := func(farbe: Color, rau: float, metall: float) -> StandardMaterial3D:
		var m := StandardMaterial3D.new()
		m.albedo_color = farbe.linear_to_srgb()
		m.roughness = rau
		m.metallic = metall
		return m
	# Torbogen: Klinkerfüße, verputzte Pfeiler und Giebel, darüber die gewölbte Blechhaube
	var p := PackedVector2Array([Vector2(-1.38, 2.30), Vector2(-1.18, 2.46), Vector2(-0.95, 2.70), Vector2(-0.68, 2.93), Vector2(-0.35, 3.10), Vector2(0, 3.16),
		Vector2(0.35, 3.10), Vector2(0.68, 2.93), Vector2(0.95, 2.70), Vector2(1.18, 2.46), Vector2(1.38, 2.30)])
	var fuss := Netz.new()
	var wand := Netz.new()
	for s: float in [-1.0, 1.0]:
		fuss.kasten(Vector3(0.86 * s, 0.20, 0), Vector3(0.62, 0.84, 0.58))
		wand.kasten(Vector3(0.83 * s, 1.36, 0), Vector3(0.52, 1.60, 0.46))
	var innen := PackedVector2Array([Vector2(-1.09, 2.52)])
	for i in range(2, 9):
		innen.append(p[i] - Vector2(0, 0.03))
	innen.append(Vector2(1.09, 2.52))
	wand.giebel(innen, 2.14, 0.23, false)
	var haube := Netz.new()
	haube.schale(p, 0.42, 0.06, false)
	_netze["pfosten_tor_bogen_fern"] = haube.fertig(fest.call(Color(0.150, 0.158, 0.165), 0.5, 0.35), fuss.fertig(klinker, wand.fertig(putz)))
	# Ziegeldach: zwei Sandsteinpfeiler, darauf Holzstreben, Rähm und ein Satteldach mit dem First über der Grenze
	var pfeiler := Netz.new()
	var holz := Netz.new()
	for s: float in [-1.0, 1.0]:
		pfeiler.kasten(Vector3(1.21 * s, 0.93, 0), Vector3(0.42, 2.10, 0.42))
		pfeiler.kasten(Vector3(1.21 * s, 2.02, 0), Vector3(0.52, 0.10, 0.52))
		holz.kasten(Vector3(1.21 * s, 2.48, 0), Vector3(0.16, 0.84, 0.16))
		holz.kasten(Vector3(1.21 * s, 2.88, 0), Vector3(0.13, 0.13, 1.44))
		for q: float in [-1.0, 1.0]:
			holz.holm(Vector3(1.21 * s, 2.34, 0), Vector3(1.21 * s + 0.44 * q, 2.86, 0), 0.13, 0.11)
	holz.kasten(Vector3(0, 2.93, 0), Vector3(3.20, 0.13, 0.13))
	var first := PackedVector2Array([Vector2(-0.86, 2.92), Vector2(0, 3.48), Vector2(0.86, 2.92)])
	holz.giebel(PackedVector2Array([Vector2(-0.74, 2.95), Vector2(0, 3.43), Vector2(0.74, 2.95)]), 2.94, 1.52, true)
	var dach := Netz.new()
	dach.schale(first, 1.66, 0.07, true)
	dach.kasten(Vector3(0, 3.48, 0), Vector3(3.32, 0.09, 0.17))
	var ziegel: StandardMaterial3D = TexLib.tri_material("roof_tiles", 1.0).duplicate()
	ziegel.albedo_color = Color(0.46, 0.66, 0.80)              # verwittert, graubraun
	_netze["pfosten_tor_ziegeldach_fern"] = dach.fertig(ziegel, holz.fertig(fest.call(Color(0.075, 0.030, 0.022), 0.8, 0.0), pfeiler.fertig(stein)))
	for teil: String in ["pfosten_tor_bogen", "pfosten_tor_ziegeldach"]:
		_netze[teil + "_nah"] = _netze[teil + "_fern"]
	# Torflügel mit Spiralen, 1 m breit, zur Mitte hin ansteigend
	var g := Netz.new()
	var oben := func(x: float) -> float: return 1.55 + 0.55 * sin(PI * 0.5 * (x + 0.5))
	for i in 10:
		g.kasten(Vector3(i / 9.0 * 0.92 - 0.46, 0.74, 0), Vector3(0.016, 1.32, 0.016))
	for x: float in [-0.48, 0.48]:
		g.kasten(Vector3(x, (oben.call(x) + 0.06) * 0.5, 0), Vector3(0.036, oben.call(x) - 0.06, 0.036))
	for y: float in [0.12, 0.70, 1.40]:
		g.kasten(Vector3(0, y, 0), Vector3(0.98, 0.036, 0.024))
	for i in 8:
		var x := i / 8.0 - 0.5
		g.holm(Vector3(x, oben.call(x), 0), Vector3(x + 0.125, oben.call(x + 0.125), 0), 0.036, 0.024)
	for q: Array in [[0.0, 1.05, 0.27], [0.0, 1.05, 0.18], [0.0, 1.05, 0.09], [-0.27, 1.58, 0.13], [-0.27, 1.58, 0.065], [0.18, 1.70, 0.24], [0.18, 1.70, 0.15], [0.18, 1.70, 0.07]]:
		g.ring(Vector3(q[0], q[1], 0.014), q[2], 0.020, 1.0, 1.0, 20)
	_netze["fluegel_spirale_nah"] = g.fertig(_stoff("", 0.55, 0.2))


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

	func ring(m: Vector3, r: float, b: float, f: float, teil := 1.0, ecken := 8) -> void:
		## Flacher Ring aus acht Stücken, von beiden Seiten sichtbar. teil 0,5: nur der obere Bogen
		for k in roundi(ecken * teil):
			var a := TAU * k / ecken
			var z := TAU * (k + 1) / ecken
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

	func rohr(y: float, r: float) -> void:
		## Runder Holm über die ganze Feldlänge, sechs Seiten
		for k in 6:
			var e := func(q: int) -> Vector3: return Vector3(0, y + sin(TAU * q / 6.0) * r, cos(TAU * q / 6.0) * r)
			var u: Vector3 = e.call(k)
			var o: Vector3 = e.call(k + 1)
			viereck(u + Vector3(-0.5, 0, 0), o + Vector3(-0.5, 0, 0), o + Vector3(0.5, 0, 0), u + Vector3(0.5, 0, 0), Vector3(0, (u.y + o.y) * 0.5 - y, (u.z + o.z) * 0.5).normalized())

	func schweif(x: float, ab: float, weit: float, y0: float, y1: float, d: float, f: float) -> void:
		## Geschweifter Anlauf vom Pfeiler bei x hinunter auf den Sockel: von ab um weit, die Vorzeichen geben die Seite
		for k in 5:
			var e := func(q: int, z: float) -> Vector3: return Vector3(x + (ab + weit * pow(1.0 - q / 5.0, 2.2)) * f, lerpf(y0, y1, q / 5.0), z)
			var innen := func(q: int, z: float) -> Vector3: return Vector3(x + ab * f, lerpf(y0, y1, q / 5.0), z)
			for z: float in [d, -d]:
				var p := [innen.call(k, z), innen.call(k + 1, z), e.call(k + 1, z), e.call(k, z)]
				if (weit > 0.0) != (z > 0.0):
					p = [p[3], p[2], p[1], p[0]]
				viereck(p[0], p[1], p[2], p[3], Vector3(0, 0, signf(z)))
			var u: Vector3 = e.call(k, d)
			var o: Vector3 = e.call(k + 1, d)
			var tief := Vector3(0, 0, -2.0 * d)
			var norm := Vector3((o.y - u.y) * signf(weit), absf(u.x - o.x) / f, 0).normalized()
			if weit > 0.0:
				viereck(u, o, o + tief, u + tief, norm)
			else:
				viereck(u + tief, o + tief, o, u, norm)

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

	func sockel(h: float, b: float, f: float) -> void:
		## Sockel mit leicht vorstehender Abdeckplatte, oben zu beiden Seiten abgeschrägt
		kasten(Vector3(0, h * 0.5 - 0.13, 0), Vector3(1.0, h + 0.12, b))
		for s: float in [-1.0, 1.0]:
			var u := Vector3(0.5 * s, h - 0.07, (b * 0.5 + 0.03) * s)
			var o := Vector3(0.5 * s, h - 0.02, (b * 0.5 + 0.03) * s)
			var m := Vector3(0.5 * s, h + 0.015, 0.0)
			var q := Vector3(-s, 0, 0)
			viereck(u + q, o + q, o, u, Vector3(0, 0, s))
			viereck(o + q, m + q, m, o, Vector3(0, 0.98, 0.2 * s))
			viereck(Vector3(-u.x, u.y, b * 0.5 * s), u + q, u, Vector3(u.x, u.y, b * 0.5 * s), Vector3.DOWN)

	func schaft(x: float, bx: float, bz: float, h: float) -> void:
		## Schlichter Pfeiler aus einem Stück mit flacher Spitze
		kasten(Vector3(x, h * 0.5 - 0.12, 0), Vector3(bx, h, bz))
		spitze(x, h - 0.12 + 0.0, bx * 0.5, bz * 0.5, 0.10)

	func kugel(x: float, y: float, r: float, f: float, rund := 8, hoch := 4) -> void:
		## Kugel auf dem Pfeilerkopf, x in Feldlängen
		for i in hoch:
			for k in rund:
				var e := func(a: int, b: int) -> Vector3:
					var h := PI * (0.12 + 0.88 * a / hoch) - PI * 0.5
					return Vector3(cos(TAU * b / rund) * cos(h), sin(h), -sin(TAU * b / rund) * cos(h))
				var q := [e.call(i, k), e.call(i + 1, k), e.call(i + 1, k + 1), e.call(i, k + 1)]
				var o := v.size()
				for w: Vector3 in q:
					v.append(Vector3(x + w.x * r * f, y + w.y * r, w.z * r))
					n.append(w)
					u.append(Vector2.ZERO)
				i_vier(o)

	func i_vier(k: int) -> void:
		i.append_array(PackedInt32Array([k, k + 1, k + 2, k, k + 2, k + 3]))

	func dach(y: float, b: float, h: float) -> void:
		## Satteldach einer Mauerabdeckung über die ganze Feldlänge
		for s: float in [-1.0, 1.0]:
			var o := Vector3(0.5 * s, y, b * 0.5 * s)
			var m := Vector3(0.5 * s, y + h, 0.0)
			var q := Vector3(-s, 0, 0)
			viereck(o + q, m + q, m, o, Vector3(0, b * 0.5, h * s).normalized())
			viereck(Vector3(-o.x, y, 0.0), o + q, o, Vector3(o.x, y, 0.0), Vector3.DOWN)

	func holm(p: Vector3, q: Vector3, h: float, d: float) -> void:
		## Schräger Flacheisenstab von p nach q, von beiden Seiten und oben sichtbar
		var o := Vector3(0, h * 0.5, 0)
		var z := Vector3(0, 0, d * 0.5)
		viereck(p - o + z, p + o + z, q + o + z, q - o + z, Vector3(0, 0, 1))
		viereck(q - o - z, q + o - z, p + o - z, p - o - z, Vector3(0, 0, -1))
		viereck(p + o + z, p + o - z, q + o - z, q + o + z, Vector3.UP)

	func pfeiler(x: float, bx: float, bz: float, h: float, ab := -INF) -> void:
		## ab: nur der Kopf ab dieser Höhe, der Schaft steht in einem anderen Werkstoff
		if ab == -INF:
			kasten(Vector3(x, h * 0.5 - 0.12, 0), Vector3(bx, h - 0.06, bz))
		kasten(Vector3(x, h - 0.10, 0), Vector3(bx * 1.22, 0.09, bz * 1.22))
		spitze(x, h - 0.055, bx * 0.61, bz * 0.61, 0.11)

	func _ort(p: Vector2, e: float, quer: bool) -> Vector3:
		## Punkt eines Querschnitts p in der Tiefe e. quer: Der Querschnitt steht quer zur Grenze, die Tiefe läuft an ihr entlang
		return Vector3(e, p.y, -p.x) if quer else Vector3(p.x, p.y, e)

	func schale(p: PackedVector2Array, tief: float, d: float, quer: bool) -> void:
		## Dachhaut über dem Querschnitt p, von -tief bis tief, d dick
		for k in p.size() - 1:
			var a := p[k]
			var b := p[k + 1]
			var u := Vector2(0, -d)
			var norm := (b - a).orthogonal().normalized()
			norm = norm if norm.y > 0.0 else -norm
			viereck(_ort(a, tief, quer), _ort(a, -tief, quer), _ort(b, -tief, quer), _ort(b, tief, quer), _ort(norm, 0.0, quer))
			viereck(_ort(a + u, -tief, quer), _ort(a + u, tief, quer), _ort(b + u, tief, quer), _ort(b + u, -tief, quer), -_ort(norm, 0.0, quer))
			viereck(_ort(a + u, tief, quer), _ort(a, tief, quer), _ort(b, tief, quer), _ort(b + u, tief, quer), _ort(Vector2.ZERO, 1.0, quer))
			viereck(_ort(b + u, -tief, quer), _ort(b, -tief, quer), _ort(a, -tief, quer), _ort(a + u, -tief, quer), _ort(Vector2.ZERO, -1.0, quer))
		_stirn(p[0], p[0].y - d, tief, quer, -1.0)
		_stirn(p[-1], p[-1].y - d, tief, quer, 1.0)

	func giebel(p: PackedVector2Array, y0: float, tief: float, quer: bool) -> void:
		## Wand von y0 bis unter den Querschnitt p, 2 tief dick
		for k in p.size() - 1:
			var a := p[k]
			var b := p[k + 1]
			var au := Vector2(a.x, y0)
			var bu := Vector2(b.x, y0)
			viereck(_ort(au, tief, quer), _ort(a, tief, quer), _ort(b, tief, quer), _ort(bu, tief, quer), _ort(Vector2.ZERO, 1.0, quer))
			viereck(_ort(bu, -tief, quer), _ort(b, -tief, quer), _ort(a, -tief, quer), _ort(au, -tief, quer), _ort(Vector2.ZERO, -1.0, quer))
			viereck(_ort(au, -tief, quer), _ort(au, tief, quer), _ort(bu, tief, quer), _ort(bu, -tief, quer), Vector3.DOWN)
		_stirn(p[0], y0, tief, quer, -1.0)
		_stirn(p[-1], y0, tief, quer, 1.0)

	func _stirn(p: Vector2, y0: float, tief: float, quer: bool, seite: float) -> void:
		var u := Vector2(p.x, y0)
		viereck(_ort(u, tief * seite, quer), _ort(p, tief * seite, quer), _ort(p, -tief * seite, quer), _ort(u, -tief * seite, quer), _ort(Vector2(seite, 0), 0.0, quer))

	func karte(y0: float, y1: float) -> void:
		viereck(Vector3(-0.5, y0, 0), Vector3(-0.5, y1, 0), Vector3(0.5, y1, 0), Vector3(0.5, y0, 0), Vector3(0, 0, 1))

	func fertig(m: Material, dazu: ArrayMesh = null) -> ArrayMesh:
		## dazu: Netz, an das dieses als weitere Fläche mit eigenem Werkstoff angehängt wird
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
		var netz := dazu if dazu != null else ArrayMesh.new()
		netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		Ladetakt.netz(a)
		netz.surface_set_material(netz.get_surface_count() - 1, m)
		return netz
