class_name DampferMaschine
extends Node3D
## Innenausbau eines Raddampfers mittschiffs, solange der Spieler an Bord ist: Die Modelle sind für den Blick von außen gebaut, ihre Decks
## haben keine Unterseite. Hier kommen Decke und Wände des Maschinenraums dazu und die Maschine selbst: Kurbelwelle zwischen den Rädern,
## zwei um 90 Grad versetzte Kurbeln mit Treibstangen, die im Takt der Schaufelräder aus dem Schacht auftauchen. Ein Netz für den Ausbau,
## eins für die Kurbelwelle, zwei Stangen: vier Zeichenaufrufe, nur auf diesem einen Schiff.

const HUB := 0.62                 # Kurbelhalbmesser
const STAHL := 22
const WEISS := 5
const HOLZ := 7
const MESSING := 11
const ROT := 12
const SCHWARZ := 10

var _welle: MeshInstance3D
var _stangen: Array[MeshInstance3D] = []
var _y := 1.1
var raum := Vector3.ZERO         # halbe Breite, Deckenhöhe, halbe Länge des ausgebauten Raums, für die Kamera
var _st: SurfaceTool


static func neu(b: Dictionary) -> DampferMaschine:
	var d: Dictionary = b["d"]
	if d["rad"] == null:
		return null
	var m := DampferMaschine.new()
	m.name = "Maschine"
	m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	(b["node"] as Node3D).add_child(m)
	m._bauen(d)
	return m


func _bauen(d: Dictionary) -> void:
	position.z = float(d["rad"][0]) - float(d["laenge"]) * 0.5
	_y = d["rad"][2]
	var deck := 1.5
	var decke := float(d["fuehrer"][2]) - 0.16
	var halb := float(d["rumpfbreite"]) * 0.5 - 0.14
	var stoff := SteamerModel._material("anleger", "koerper")
	raum = Vector3(halb - 0.2, decke - 0.25, 3.5)
	_beginn()
	# Decke aus weißen Brettern mit Unterzügen, Wände zu den Radkästen
	_kasten(Vector3(0, decke, 0), Vector3(halb * 2.0, 0.05, 7.2), WEISS)
	for i in 6:
		_kasten(Vector3(0, decke - 0.08, -3.5 + i * 1.4), Vector3(halb * 2.0, 0.12, 0.09), WEISS)
	for s: float in [-1.0, 1.0]:
		_kasten(Vector3(s * halb, (deck + decke) * 0.5, 0), Vector3(0.05, decke - deck, 7.2), WEISS)
		_kasten(Vector3(s * (halb - 0.03), deck + 0.45, 0), Vector3(0.03, 0.9, 7.2), HOLZ)
	# Schacht: Süllrand, dunkler Grund, Geländer mit Messinghandlauf
	_kasten(Vector3(0, deck + 0.05, 0), Vector3(1.7, 0.06, 1.8), SCHWARZ)
	for s: float in [-1.0, 1.0]:
		_kasten(Vector3(s * 0.88, deck + 0.10, 0), Vector3(0.06, 0.2, 1.94), ROT)
		_kasten(Vector3(0, deck + 0.10, s * 0.94), Vector3(1.82, 0.2, 0.06), ROT)
		_kasten(Vector3(s * 0.88, deck + 0.95, 0), Vector3(0.05, 0.05, 1.94), MESSING)
		_kasten(Vector3(0, deck + 0.95, s * 0.94), Vector3(1.82, 0.05, 0.05), MESSING)
		_kasten(Vector3(s * 0.88, deck + 0.55, 0), Vector3(0.025, 0.025, 1.94), STAHL)
		_kasten(Vector3(0, deck + 0.55, s * 0.94), Vector3(1.82, 0.025, 0.025), STAHL)
		for t: float in [-1.0, 1.0]:
			_kasten(Vector3(s * 0.88, deck + 0.5, t * 0.94), Vector3(0.045, 0.95, 0.045), STAHL)
		# Lagerböcke der Kurbelwelle und Dampfrohre zum Kessel
		_kasten(Vector3(s * 0.70, deck + 0.16, 0), Vector3(0.16, 0.42, 0.5), ROT)
		_rohr(Vector3(s * 0.55, deck, 0.72), Vector3(s * 0.55, decke, 0.72), 0.07, MESSING)
	# Fahrstand: Säule des Telegrafen und Manometertafel
	_rohr(Vector3(0.0, deck + 0.2, -0.80), Vector3(0.0, deck + 1.15, -0.80), 0.05, MESSING)
	_telegraf(Vector3(0.0, deck + 1.28, -0.80))
	_kasten(Vector3(0.0, decke - 0.42, 0.80), Vector3(0.95, 0.34, 0.05), HOLZ)
	for i in 3:
		_rohr(Vector3(-0.3 + i * 0.3, decke - 0.42, 0.79), Vector3(-0.3 + i * 0.3, decke - 0.42, 0.74), 0.11, MESSING)
		var uhr := Vector3(-0.3 + i * 0.3, decke - 0.42, 0.735)
		_rohr(uhr + Vector3(0, 0, 0.055), uhr, 0.095, WEISS)
		for k in 9:
			var w := deg_to_rad(-135.0 + k * 33.75)
			var strich := Vector3(sin(w), cos(w), 0.0)
			_rohr(uhr + strich * 0.072, uhr + strich * 0.088, 0.003, SCHWARZ)
		var zeiger := deg_to_rad(-60.0 + i * 55.0)
		_rohr(uhr - Vector3(sin(zeiger), cos(zeiger), 0.0) * 0.02, uhr + Vector3(sin(zeiger), cos(zeiger), 0.0) * 0.07, 0.004, SCHWARZ)
	add_child(_ende(stoff))
	_beginn()
	_rohr(Vector3(-halb, 0, 0), Vector3(-0.42, 0, 0), 0.10, STAHL)
	_rohr(Vector3(0.42, 0, 0), Vector3(halb, 0, 0), 0.10, STAHL)
	_rohr(Vector3(-0.10, 0, 0), Vector3(0.10, 0, 0), 0.10, STAHL)
	for k in 2:
		var x := -0.26 if k == 0 else 0.26
		var r := Vector3(0, HUB, 0) if k == 0 else Vector3(0, 0, HUB)
		_rohr(Vector3(x - 0.10, 0, 0) + r, Vector3(x + 0.10, 0, 0) + r, 0.075, STAHL)
		for s: float in [-1.0, 1.0]:
			_kasten(Vector3(x + s * 0.13, 0, 0) + r * 0.5, Vector3(0.07, absf(r.y) + 0.26, absf(r.z) + 0.26), STAHL)
	_welle = _ende(stoff)
	_welle.position.y = _y
	add_child(_welle)
	_beginn()
	_kasten(Vector3(0, 0, 0.0), Vector3(0.12, 0.26, 0.26), MESSING)
	_rohr(Vector3(0, 0, 0.1), Vector3(0, 0, 1.9), 0.05, STAHL)
	var stange := _ende(stoff)
	for k in 2:
		var s := stange if k == 0 else stange.duplicate() as MeshInstance3D
		add_child(s)
		_stangen.append(s)
	schritt(0.0, Vector3.ZERO)


## w = Drehwinkel der Schaufelräder (boats.gd), stand = Ort des Spielers; vom Oberdeck aus ist nichts davon zu sehen
func schritt(w: float, stand: Vector3) -> void:
	visible = stand.y < _y + 1.5
	if not visible or _welle == null:
		return
	_welle.rotation.x = w
	for k in 2:
		var a := w + (0.0 if k == 0 else PI * 0.5)
		var zapfen := Vector3(-0.26 if k == 0 else 0.26, _y + cos(a) * HUB, sin(a) * HUB)
		var kreuz := Vector3(zapfen.x, _y - 1.75, 0.35)             # Kolbenstange tief im Schacht
		_stangen[k].transform = Transform3D(Basis.looking_at(zapfen - kreuz, Vector3.RIGHT), zapfen)


func _beginn() -> void:
	_st = SurfaceTool.new()
	_st.begin(Mesh.PRIMITIVE_TRIANGLES)


func _ende(stoff: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = _st.commit()
	mi.material_override = stoff
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = 60.0
	return mi


## Maschinentelegraf: Messingtrommel mit weißem Zifferblatt auf beiden Seiten, Zeiger und Hebel
func _telegraf(m: Vector3) -> void:
	_rohr(m + Vector3(-0.07, 0, 0), m + Vector3(0.07, 0, 0), 0.17, MESSING)
	for s: float in [-1.0, 1.0]:
		_rohr(m, m + Vector3(s * 0.073, 0, 0), 0.145, WEISS)
		for k in 7:
			var w := deg_to_rad(-90.0 + k * 30.0)
			var strich := Vector3(0.0, cos(w), sin(w))
			var v := m + Vector3(s * 0.073, 0, 0)
			_rohr(v + strich * 0.085, v + strich * 0.138, 0.004, SCHWARZ)
		_rohr(m + Vector3(s * 0.07, 0, 0), m + Vector3(s * 0.09, 0, 0), 0.022, MESSING)
		_rohr(m + Vector3(s * 0.078, -0.02, 0), m + Vector3(s * 0.078, 0.11, 0), 0.006, ROT)
	_rohr(m + Vector3(0, 0.16, 0), m + Vector3(0, 0.30, 0), 0.012, MESSING)
	_rohr(m + Vector3(0, 0.30, 0), m + Vector3(0, 0.40, 0), 0.02, HOLZ)


func _ecke(p: Vector3, n: Vector3, uv: Vector2, stoff: int) -> void:
	_st.set_color(Color(stoff * 8.0 / 255.0, 0.8, 0.4, 1.0))
	_st.set_normal(n)
	_st.set_uv(uv)
	_st.add_vertex(p)


func _kasten(m: Vector3, g: Vector3, stoff: int) -> void:
	for achse in 3:
		for s: float in [-1.0, 1.0]:
			var n := Vector3.ZERO
			n[achse] = s
			var u := Vector3.ZERO
			u[(achse + 1) % 3] = 1.0
			var v := n.cross(u)
			var hu := g[(achse + 1) % 3] * 0.5
			var hv := absf(v.dot(g)) * 0.5
			var c := m + n * g[achse] * 0.5
			var e: Array = []
			for q: Vector2 in [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(1, -1)]:
				e.append([c + u * q.x * hu + v * q.y * hv, Vector2(q.x * hu, q.y * hv) + Vector2(m.x + m.y, m.z)])
			for i: int in [0, 1, 2, 0, 2, 3]:
				_ecke(e[i][0], n, e[i][1], stoff)


func _rohr(a: Vector3, b: Vector3, r: float, stoff: int) -> void:
	var d := (b - a).normalized()
	var x := d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized()
	var y := d.cross(x)
	var l := a.distance_to(b)
	var teile := 32 if r > 0.08 else (12 if r > 0.015 else 6)          # Trommeln und Zifferblätter sieht man aus einem halben Meter
	for i in teile:
		var p := TAU * i / teile
		var q := TAU * (i + 1) / teile
		var n := x * cos(p) + y * sin(p)
		var m := x * cos(q) + y * sin(q)
		for e: Array in [[a + n * r, n, 0.0, p], [b + m * r, m, l, q], [b + n * r, n, l, p], [a + n * r, n, 0.0, p], [a + m * r, m, 0.0, q], [b + m * r, m, l, q]]:
			_ecke(e[0], e[1], Vector2(e[2], float(e[3]) * r), stoff)
		for e: Array in [[b, d, m, n], [a, -d, n, m]]:
			_ecke(e[0], e[1], Vector2.ZERO, stoff)
			_ecke((e[0] as Vector3) + (e[2] as Vector3) * r, e[1], Vector2(r, 0), stoff)
			_ecke((e[0] as Vector3) + (e[3] as Vector3) * r, e[1], Vector2(0, r), stoff)
