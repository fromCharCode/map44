class_name DampferDeck
extends RefCounted
## Begehbare Decks eines Schiffs in seinen eigenen Koordinaten (x Steuerbord, y über Wasser, z achtern).
## Gelaufen wird nicht mit der Physik der Welt, sondern auf einer Karte der Standhöhen (assets/models/schiffe/decks.json, erzeugt von
## tools/flotte/decks.py). Das Schiff bewegt sich je Bild und rollt leicht: Ein Körper mit Zusammenstößen würde darauf zittern oder
## durch dünne Decks fallen. Auf der Karte gibt es keinen Ort neben dem Deck, und Reling, Bänke und Wände sind darin schon ausgespart.
## Decks sind über „Tore“ verbunden: schritt = Lücke zwischen Bänken, tuer und treppe mit kurzer Blende, bruecke = Niedergang der Besatzung.

const PLAN := "res://assets/models/schiffe/decks.json"
const ZELLE := 0.1
const STUFE := 0.42

static var _plan := {}

var tore: Array = []             # [{a, b (Vector3), art}]
var _x0 := 0.0
var _z0 := 0.0
var _nx := 0
var _nz := 0
var _lagen := 0
var _hoehe := PackedByteArray()
var _deck := PackedByteArray()
var _koerper: TriangleMesh       # Wände und Decks für den Blick der Kamera, aus der zweiten Ausbaustufe (der dritten fehlen Niedergänge und Kästen)


static func fuer(key: String) -> DampferDeck:
	if _plan.is_empty():
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(PLAN))
		_plan = d if d is Dictionary else {"": {}}
	if not _plan.has(key):
		return null
	var p: Dictionary = _plan[key]
	var k := DampferDeck.new()
	k._x0 = p["x0"]
	k._z0 = p["z0"]
	k._nx = p["nx"]
	k._nz = p["nz"]
	k._lagen = p["lagen"]
	var n := k._nx * k._nz * k._lagen
	k._hoehe = Marshalls.base64_to_raw(p["hoehe"]).decompress(n, FileAccess.COMPRESSION_DEFLATE)
	k._deck = Marshalls.base64_to_raw(p["deck"]).decompress(n, FileAccess.COMPRESSION_DEFLATE)
	if k._hoehe.size() != n or k._deck.size() != n:
		return null
	for t: Dictionary in p["tore"]:
		k.tore.append({"a": Vector3(t["a"][0], t["a"][1], t["a"][2]), "b": Vector3(t["b"][0], t["b"][1], t["b"][2]), "art": String(t["art"])})
	return k


## Netz für die Kamera; einmal beim Betreten
func koerper_aus(n: Node3D) -> void:
	var mi := n.get_node_or_null("L1") as MeshInstance3D
	if mi:
		_koerper = mi.mesh.generate_triangle_mesh()


## Index der Zelle mit der Standhöhe, die y am nächsten kommt, oder -1
func _zelle(x: float, z: float, y: float, spiel: float) -> int:
	var i := int(floor((x - _x0) / ZELLE))
	var k := int(floor((z - _z0) / ZELLE))
	if i < 0 or k < 0 or i >= _nx or k >= _nz:
		return -1
	var best := -1
	var ab := spiel
	for l in _lagen:
		var q := (l * _nx + i) * _nz + k
		var h := _hoehe[q]
		if h > 0:
			var e := absf(h * 0.05 - 0.025 - y)
			if e <= ab:
				ab = e
				best = q
	return best


func hoehe(x: float, z: float, y: float, spiel := STUFE) -> float:
	var q := _zelle(x, z, y, spiel)
	return NAN if q < 0 else _hoehe[q] * 0.05 - 0.025


func deck(p: Vector3) -> int:
	var q := _zelle(p.x, p.z, p.y, STUFE + 0.1)
	return 0 if q < 0 else int(_deck[q])


func _frei(x: float, z: float, y: float, sperren: Array) -> bool:
	for s: Vector3 in sperren:
		if absf(s.y - y) < 1.0 and Vector2(s.x - x, s.z - z).length_squared() < 0.16:
			return false
	return _zelle(x, z, y, STUFE) >= 0


## Ein Schritt um d in der Ebene, an Wänden entlang gleitend. Gibt den neuen Stand (Höhe unverändert geglättet vom Aufrufer)
func schritt(p: Vector3, d: Vector2, sperren: Array = []) -> Vector3:
	var n := maxi(1, int(ceil(d.length() / 0.05)))
	var e := d / n
	for _i in n:
		var ziel := Vector2.INF
		for w: float in [0.0, 0.5, -0.5]:                    # weicht schräg aus, dabei bleibt nur der Anteil in Gehrichtung
			var v := e.rotated(w) * cos(w)
			if _frei(p.x + v.x, p.z + v.y, p.y, sperren):
				ziel = v
				break
		if not ziel.is_finite():
			ziel = _luecke(p, e, sperren)
		if not ziel.is_finite():
			for w: float in [1.0, -1.0, 1.35, -1.35]:
				var v := e.rotated(w) * cos(w)
				if _frei(p.x + v.x, p.z + v.y, p.y, sperren):
					ziel = v
					break
		if not ziel.is_finite():
			break
		# Vector3 rechnet mit halber Genauigkeit: Genau auf einer Zellgrenze kann der gerundete Ort neben dem geprüften liegen
		var neu := Vector3(p.x + ziel.x, p.y, p.z + ziel.y)
		neu.y = hoehe(neu.x, neu.z, p.y)
		if is_nan(neu.y):
			break
		p = neu
	return p


## Durchgänge zwischen Bänken und Türen sind schmal: Liegt bis 40 cm neben dem Weg eine Lücke nach vorn, rückt die Figur dorthin
func _luecke(p: Vector3, e: Vector2, sperren: Array) -> Vector2:
	var vor := e.normalized()
	var quer := Vector2(-vor.y, vor.x)
	var offen := [true, true]
	for k in range(1, 5):
		for s in 2:
			if not offen[s]:
				continue
			var q := quer * (0.1 * k * (1.0 if s == 0 else -1.0))
			if not _frei(p.x + q.x, p.z + q.y, p.y, sperren):
				offen[s] = false
			elif _frei(p.x + q.x + vor.x * 0.12, p.z + q.y + vor.y * 0.12, p.y, sperren) and _frei(p.x + q.x + vor.x * 0.25, p.z + q.y + vor.y * 0.25, p.y, sperren):
				return q.normalized() * e.length() * 0.7
	return Vector2.INF


## Nächster begehbarer Ort
func nahe(p: Vector3, weit := 2.5, spiel := 0.9) -> Vector3:
	var r := int(weit / ZELLE)
	var best := Vector3.INF
	var bd := INF
	for a in range(-r, r + 1):
		for b in range(-r, r + 1):
			var x := p.x + a * ZELLE
			var z := p.z + b * ZELLE
			var h := hoehe(x, z, p.y, spiel)
			if is_nan(h):
				continue
			var e := a * a + b * b + absf(h - p.y) * 40.0
			if e < bd:
				bd = e
				best = Vector3(x, h, z)
	return best


## Weg von Deck zu Deck: Tore der Reihe nach als [Eingang, Ausgang, Art]. Leer = dasselbe Deck oder kein Weg
func weg(von: int, nach: int, mit_bruecke := true) -> Array:
	if von == nach or von == 0 or nach == 0:
		return []
	var her := {von: []}
	var offen: Array = [von]
	while not offen.is_empty():
		var d: int = offen.pop_front()
		for t: Dictionary in tore:
			if String(t["art"]) == "bruecke" and not mit_bruecke:
				continue
			for r: Array in [[t["a"], t["b"]], [t["b"], t["a"]]]:
				if deck(r[0]) != d:
					continue
				var z := deck(r[1])
				if z == 0 or her.has(z):
					continue
				her[z] = (her[d] as Array) + [[r[0], r[1], t["art"]]]
				if z == nach:
					return her[z]
				offen.append(z)
	return []


## Fußweg auf einem Deck als Eckpunkte (Breitensuche auf der Karte, je Aufruf höchstens einmal je Deck nötig)
func pfad(von: Vector3, nach: Vector3) -> PackedVector3Array:
	var aus := PackedVector3Array()
	var a := _zelle(von.x, von.z, von.y, 0.6)
	var b := _zelle(nach.x, nach.z, nach.y, 0.6)
	if a < 0 or b < 0:
		return aus
	var her := {a: -1}
	var reihe := PackedInt32Array([a])
	var i := 0
	while i < reihe.size() and not her.has(b):
		var q := reihe[i]
		i += 1
		var h := _hoehe[q] * 0.05 - 0.025
		var k := q % _nz
		var x := (q / _nz) % _nx
		for r: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
			var n := _zelle(_x0 + (x + r.x + 0.5) * ZELLE, _z0 + (k + r.y + 0.5) * ZELLE, h, STUFE)
			if n >= 0 and not her.has(n):
				her[n] = q
				reihe.append(n)
	if not her.has(b):
		return aus
	var c := b
	while c >= 0:
		aus.append(Vector3(_x0 + ((c / _nz) % _nx + 0.5) * ZELLE, _hoehe[c] * 0.05 - 0.025, _z0 + (c % _nz + 0.5) * ZELLE))
		c = her[c]
	aus.reverse()
	return aus


## Freier Anteil der Strecke von a nach b (Schiffskoordinaten), damit die Kamera nicht hinter Wände gerät
func sicht(a: Vector3, b: Vector3) -> float:
	if _koerper == null:
		return 1.0
	var t := _koerper.intersect_segment(a, b)
	if t.is_empty():
		return 1.0
	return clampf(((t["position"] as Vector3).distance_to(a) - 0.2) / maxf(a.distance_to(b), 0.01), 0.0, 1.0)
