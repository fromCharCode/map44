class_name Nahtexte
extends Node3D
## Schriften in der Stadt (Hausnummern, Straßenschilder, Ladenschilder, Aushänge) entstehen erst, wenn die Kamera in ihre Nähe kommt.
## Grund: Jedes Label3D ist ein Knoten mit eigenem Netz und mehreren kleinen Grafikpuffern, und jeder Puffer belegt unter Metal
## mindestens eine Seite zu 16 KB. Bei sechs Kacheln standen über 19 000 davon im Speicher, zu lesen sind immer nur ein paar Dutzend.
## Weiter entfernt blendet visibility_range_end sie ohnehin aus, am Bild ändert sich nichts.
## Der Kachel-Thread sammelt die Eigenschaften, gebaut wird im Hauptthread: Schriften und Textserver sind nicht threadsicher.

const RASTER := [50.0, 150.0]          # Zellgröße für kurze und für weite Sichtweiten
const GRENZE := 110.0                  # bis zu dieser Sichtweite gilt eine Schrift als kurz sichtbar
const VORLAUF := 14.0                  # so weit vor der Sichtweite entsteht eine Schrift
const NACHLAUF := 30.0                 # so weit dahinter wird sie wieder frei
const SCHRITT := 5.0                   # neu geprüft wird, wenn sich die Kamera so weit bewegt hat
const RUHE_US := 700                   # Rechenzeit je Bild für alle Kacheln zusammen
const STAU_US := 3000                  # nach einem Sprung der Kamera oder beim Start

static var _bild := -1
static var _us := 0
static var ms := 0.0                   # Diagnose: Bauzeit in diesem Bild (dev/drive_bench.gd liest und leert)


class Feld:
	var texte: Array = []              # Eigenschaften je Schrift
	var knoten: Array[Node] = []
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	var reich := 0.0
	var soll := false

	func weit(q: Vector2) -> float:
		return q.distance_to(q.clamp(lo, hi))


var bauer: Callable                    # (Dictionary) -> Label3D
var _netze: Array[Dictionary] = [{}, {}]   # je Raster: Vector2i -> Feld
var _reich: Array[float] = [0.0, 0.0]
var _steht: Array[Feld] = []
var _offen: Array = []                 # [Entfernung, Feld], nächstes zuletzt
var _zuletzt := Vector3(INF, INF, INF)


static func an(eltern: Node3D, texte: Array, wer: Callable) -> Nahtexte:
	## Übernimmt die gesammelten Eigenschaften und leert die Liste
	var n := Nahtexte.new()
	n.name = "Nahtexte"
	n.bauer = wer
	for t: Dictionary in texte:
		n._legen(t)
	texte.clear()
	eltern.add_child(n)
	return n


func _legen(t: Dictionary) -> void:
	var o: Vector3 = (t["transform"] as Transform3D).origin if t.has("transform") else t["position"]
	var weit: float = t.get("visibility_range_end", 0.0)
	if weit <= 0.0:
		weit = 400.0                       # ohne eigene Grenze: weiter weg ist keine Schrift der Stadt zu lesen
	var g := 0 if weit <= GRENZE else 1
	var c := Vector2i(floori(o.x / RASTER[g]), floori(o.z / RASTER[g]))
	var f: Feld = _netze[g].get(c)
	if f == null:
		f = Feld.new()
		_netze[g][c] = f
	var q := Vector2(o.x, o.z)
	f.texte.append(t)
	f.lo = f.lo.min(q)
	f.hi = f.hi.max(q)
	f.reich = maxf(f.reich, weit)
	_reich[g] = maxf(_reich[g], weit)


func _process(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var p := global_transform.affine_inverse() * cam.global_position
	if p.distance_squared_to(_zuletzt) > SCHRITT * SCHRITT:
		_zuletzt = p
		_pruefen(Vector2(p.x, p.z))
	if not _offen.is_empty():
		_bauen()


func _pruefen(q: Vector2) -> void:
	_offen.clear()
	var bleibt: Array[Feld] = []
	for f in _steht:
		if f.weit(q) < f.reich + VORLAUF + NACHLAUF:
			bleibt.append(f)
			continue
		f.soll = false
		for n in f.knoten:
			n.queue_free()
		f.knoten.clear()
	_steht = bleibt
	for g in 2:
		var netz := _netze[g]
		if netz.is_empty():
			continue
		var r: float = _reich[g] + VORLAUF
		var s: float = RASTER[g]
		for cx in range(floori((q.x - r) / s), floori((q.x + r) / s) + 1):
			for cz in range(floori((q.y - r) / s), floori((q.y + r) / s) + 1):
				var f: Feld = netz.get(Vector2i(cx, cz))
				if f != null and not f.soll and f.weit(q) < f.reich + VORLAUF:
					f.soll = true
					_steht.append(f)
	for f in _steht:
		if f.knoten.size() < f.texte.size():
			_offen.append([f.weit(q), f])
	_offen.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])


func _bauen() -> void:
	var nr := Engine.get_process_frames()
	if nr != _bild:
		_bild = nr
		_us = 0
	var frei := (STAU_US if _offen.size() > 12 else RUHE_US) - _us
	if frei <= 0:
		return
	var t0 := Time.get_ticks_usec()
	while not _offen.is_empty():
		var f: Feld = _offen.back()[1]
		while f.knoten.size() < f.texte.size():
			var lb: Label3D = bauer.call(f.texte[f.knoten.size()])
			add_child(lb)
			f.knoten.append(lb)
			if Time.get_ticks_usec() - t0 > frei:
				_us += Time.get_ticks_usec() - t0
				ms += (Time.get_ticks_usec() - t0) / 1000.0
				return
		_offen.pop_back()
	_us += Time.get_ticks_usec() - t0
	ms += (Time.get_ticks_usec() - t0) / 1000.0
