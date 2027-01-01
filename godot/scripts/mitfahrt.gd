class_name Mitfahrt
extends Node
## Zu Fuß unterwegs mitfahren: Straßenbahn, Bus, Schwebebahn und Standseilbahn, dazu Bänke zum Hinsetzen.
##
## Ablauf: Drei Angebote stehen in der gemeinsamen Liste (erlebnisse.gd). Steht die Figur an einer offenen Tür, am Wagen einer Bergbahn
## oder vor einer Bank, erscheint der Hinweis, und dieselbe Taste wie beim Taxi steigt ein. Während der Fahrt bleibt die Spielfigur „zu Fuß“ (Walker.active), ihr Körper
## ruht nur und wandert als Ort mit: So laden Welt, Verkehr, Bahnen und Karte weiter um den Fahrgast herum. Die Kamera führt CamRig
## (_ride_cam) aus auge() und mitte(). Ausgestiegen wird nur bei offener Tür im Stand und nur auf einen geprüften Stehplatz.
## Fahrzeuge mit Fahrgast nimmt das Spiel nicht weg (TramUnit.mitfahrt, BusCar.mitfahrt).

enum Art {KEINE, BAHN, BUS, BERG, BANK}
enum {INNEN, AUSSEN, VORN}

const SITZHOEHE := 0.76          # Auge über der Sitzfläche
const STEHHOEHE := 1.62
const ANS_FENSTER := 0.05        # so weit lehnt man sich aus der Sitzmitte zur Scheibe
const SICHTEN := ["Fahrgast", "Von außen", "Blick nach vorn"]
## Sitze der Busse, Sitzfläche in den Koordinaten des Netzes, Blick nach vorn; der erste gehört dem Fahrer (aus tools/blender/bus_build.py)
const BUS_SITZE := {
	"Interior": [Vector3(-0.62, 0.99, -4.29), Vector3(-0.98, 0.81, -2.02), Vector3(-0.53, 0.81, -2.02), Vector3(0.53, 0.81, -2.02), Vector3(0.98, 0.81, -2.02),
		Vector3(0.53, 0.81, -1.24), Vector3(0.98, 0.81, -1.24), Vector3(0.53, 0.81, 1.16), Vector3(0.98, 0.81, 1.16), Vector3(-0.98, 0.81, 1.24), Vector3(-0.53, 0.81, 1.24),
		Vector3(0.53, 0.81, 1.94), Vector3(0.98, 0.81, 1.94), Vector3(-0.98, 0.81, 3.82), Vector3(-0.53, 0.81, 3.82), Vector3(-0.98, 0.81, 4.6), Vector3(-0.53, 0.81, 4.6),
		Vector3(-0.92, 1.17, 5.52), Vector3(-0.46, 1.17, 5.52), Vector3(0, 1.17, 5.52), Vector3(0.46, 1.17, 5.52), Vector3(0.92, 1.17, 5.52)],
	"Front_Interior": [Vector3(-0.62, 0.99, -4.29), Vector3(-0.98, 0.81, -2.02), Vector3(-0.53, 0.81, -2.02), Vector3(0.53, 0.81, -2.02), Vector3(0.98, 0.81, -2.02),
		Vector3(0.53, 0.81, -1.24), Vector3(0.98, 0.81, -1.24), Vector3(0.53, 0.81, 1.16), Vector3(0.98, 0.81, 1.16), Vector3(-0.98, 0.81, 1.24), Vector3(-0.53, 0.81, 1.24),
		Vector3(0.53, 0.81, 1.94), Vector3(0.98, 0.81, 1.94)],
	"Rear_Interior": [Vector3(-0.98, 0.81, 2.97), Vector3(-0.53, 0.81, 2.97), Vector3(0.53, 0.81, 3.14), Vector3(0.98, 0.81, 3.14), Vector3(-0.98, 0.81, 5.34), Vector3(-0.53, 0.81, 5.34),
		Vector3(-0.98, 0.81, 6.12), Vector3(-0.53, 0.81, 6.12), Vector3(-0.92, 1.17, 7.09), Vector3(-0.46, 1.17, 7.09), Vector3(0, 1.17, 7.09), Vector3(0.46, 1.17, 7.09), Vector3(0.92, 1.17, 7.09)],
}
## Bänke der Bergbahnwagen: [z der Sitzmitte, Höhe der Sitzfläche, Blick: 1 bergauf (−z), −1 talwärts], quer sitzen je drei
const WAGEN_BAENKE := {
	"sb_wagen": [[-3.66, -2.43, 1], [-3.14, -2.99, -1], [-1.98, -2.99, 1], [-1.46, -3.54, -1], [-0.30, -3.54, 1], [0.22, -4.10, -1], [1.38, -4.10, 1], [1.90, -4.65, -1], [3.06, -4.65, 1], [3.58, -5.21, -1]],
	"ss_wagen": [[-3.35, 1.84, 1], [-2.81, 1.84, -1], [-1.81, 1.56, 1], [-1.27, 1.56, -1], [-0.27, 1.28, 1], [0.27, 1.28, -1], [1.27, 1.0, 1], [1.81, 1.0, -1], [2.81, 0.73, 1], [3.35, 0.73, -1]],
}
## Die Bahnsteige der Schwebebahn liegen hinter Türen und Treppen, die nur aufgemalt sind. Dort steigt man am Eingang des
## Stationshauses ein und kommt dort auch wieder heraus: [Talstation, Bergstation]. Zur Standseilbahn führt der Weg bis an den Wagen.
const EINGANG := {"Schwebebahn": [Vector2(6043.4, -234.7), Vector2(6292.0, -328.1)]}
const BERG_NAMEN := {"Schwebebahn": ["Schwebebahn", "Loschwitz", "Oberloschwitz"], "Standseilbahn": ["Standseilbahn", "Loschwitz", "Weißer Hirsch"]}

var main: Node
var w: Walker
var art := Art.KEINE
var sicht := INNEN
var wunsch := false              # Halt angefordert: an der nächsten Haltestelle aussteigen
var angebote := {}               # je Eintrag der Liste das zuletzt gefundene Angebot: {art, text, ort, …}
var gier := 0.0                  # Blick gegenüber dem Fahrzeug, innen
var nick := -0.05
var gier_vorn := 0.0             # dasselbe beim Blick nach vorn
var gier_aussen := 0.6
var nick_aussen := -0.16
var fahrzeug: Object             # TramUnit, BusCar oder Bergbahnen
var wagen := 0
var plaetze: Array = []          # [{n: Träger, p: Augpunkt dort, g: Blickrichtung, sitz}]
var platz := 0
var anzeige := {}                # für die HUD: linie, ziel, halt, rest, hinweis
var _von := Vector3.ZERO
var _ueber := 1.0                # Übergang zwischen zwei Plätzen
var _anz_t := 0.0
var _zurueck := Vector3.ZERO     # Standort vor dem Hinsetzen
var _bankgast: Node3D
var _gepflegt: Object            # Fahrzeug, in dem zurzeit die guten Sitze und Figuren stehen
var _gepflegt_nr := 0
var _neu: Array = []             # seine Räume
var _trocken: Array[Node3D] = [] # Regenkästen des besetzten Fahrzeugs
var _baenke := {}                # Kachel -> [[x, z, Gier], …]


func setup(m: Node, walker: Walker) -> void:
	main = m
	w = walker
	process_mode = Node.PROCESS_MODE_PAUSABLE
	_anmelden(&"mitfahrt", _suche_fahrzeug, 5.0)
	_anmelden(&"bergbahn", _suche_bergbahn, 9.0)
	_anmelden(&"bank", _suche_bank, 1.6)


func _anmelden(id: StringName, suche: Callable, weit: float) -> void:
	Erlebnisse.anmelden(id, {
		"ort": func() -> Vector3:
			angebote[id] = suche.call(w.global_position)
			return (angebote[id] as Dictionary).get("ort", Vector3.INF),
		"reichweite": weit,
		"text": func() -> String: return String((angebote[id] as Dictionary).get("text", "")),
		"bereit": func() -> bool: return int((angebote[id] as Dictionary).get("art", Art.KEINE)) != Art.KEINE,
		"start": func(_m: Node) -> void: einsteigen(angebote[id]),
		"ende": func(_m: Node) -> void: aussteigen(),
		"aktiv": aktiv,
		"eingabe": eingabe,
		"abbruch": func(_m: Node) -> void: abbrechen(),
		"anzeige": func() -> Dictionary: return anzeige,
	})


func _exit_tree() -> void:
	for id: StringName in [&"mitfahrt", &"bergbahn", &"bank"]:
		Erlebnisse.abmelden(id)


func aktiv() -> bool:
	return art != Art.KEINE


# --- Eingabe ----------------------------------------------------------------------------------------------------------

## Tasten während der Fahrt (die zum Aussteigen kennt Erlebnisse)
func eingabe(_delta: float) -> bool:
	var pad: bool = main._pad_last and not Input.get_connected_joypads().is_empty()
	if art != Art.BANK and ((Input.is_action_just_pressed("camera") and not pad) or Input.is_action_just_pressed("walk_jump")):
		sicht = (sicht + 1) % 3
		main.hud.message(SICHTEN[sicht], 1.2)
		main.cam_rig._glide = 0.0
	elif Input.is_action_just_pressed("call_taxi"):
		main.hud.message("Erst aussteigen, dann das Taxi rufen" if art != Art.BANK else "Erst aufstehen, dann das Taxi rufen", 2.0)
	elif sicht == INNEN:
		for r: Array in [["walk_fwd", Vector2(0, 1)], ["walk_back", Vector2(0, -1)], ["walk_left", Vector2(-1, 0)], ["walk_right", Vector2(1, 0)]]:
			if Input.is_action_just_pressed(r[0]):
				platz_wechseln(r[1])
				break
	return true


## Nächster Platz in Blickrichtung (vor, zurück, links, rechts vom Blick aus)
func platz_wechseln(wohin: Vector2) -> void:
	var a := auge()
	var f := -a.basis.z
	var v := Vector2(f.x, f.z).normalized()
	var ziel := v * wohin.y + Vector2(-v.y, v.x) * wohin.x
	var best := -1
	var best_c := INF
	for i in plaetze.size():
		if i == platz:
			continue
		var q := lage(plaetze[i]["n"]) * (plaetze[i]["p"] as Vector3)
		var d := Vector2(q.x - a.origin.x, q.z - a.origin.z)
		var l := d.length()
		var c := d.dot(ziel)
		if c < 0.55 * l or l < 0.2:
			continue
		var kosten := l + (l - c) * 2.5 + absf(q.y - a.origin.y) * 1.5
		if kosten < best_c:
			best_c = kosten
			best = i
	if best < 0:
		return
	_von = lage(plaetze[best]["n"]).affine_inverse() * a.origin
	_ueber = 0.0
	platz = best


# --- Suchen, was in Reichweite ist -------------------------------------------------------------------------------------

func _suche_fahrzeug(p: Vector3) -> Dictionary:
	for t: TramUnit in main.trams.trams:
		if t.dead or not t.boarding() or t.head_pos.distance_to(p) > 60.0:
			continue
		for b: Node3D in t.bodies:
			if b.global_position.distance_to(p) > 11.0:
				continue
			var l := b.global_transform.affine_inverse() * p
			for d: Dictionary in t.doors.tueren(b):
				if float(d["k"]) > 0.7 and l.x > 0.5 and l.x < 3.6 and absf(l.z - float(d["z"])) < 1.9 and absf(l.y) < 1.3:
					return {"art": Art.BAHN, "f": t, "bei": b, "z": float(d["z"]), "ort": b.global_transform * Vector3(1.3, l.y, float(d["z"])), "text": "Linie %s nach %s: einsteigen" % [_linie(t), _ziel(t)]}
	for c in main.traffic.cars:
		var bus := c as BusCar
		if bus == null or not bus.at_stop or bus.door_open < 0.7 or bus.dead or bus.wrecked or bus.pos.distance_to(p) > 16.0:
			continue
		for d: Array in bus.tueren():
			var l := (d[0] as Node3D).global_transform.affine_inverse() * p - (d[1] as Vector3)
			if l.x > -0.7 and l.x < 2.4 and absf(l.z) < 1.7 and absf(l.y) < 1.4:
				return {"art": Art.BUS, "f": bus, "ort": (d[0] as Node3D).global_transform * (d[1] as Vector3), "bei": d[0], "z": (d[1] as Vector3).z, "text": "Bus %s nach %s: einsteigen" % [_linie(bus), _ziel(bus)]}
	return {}


func _suche_bergbahn(p: Vector3) -> Dictionary:
	for n in get_tree().get_nodes_in_group("bergbahn"):
		var g := n as Bergbahnen
		if g.faehrt() or g.wagen(0).global_position.distance_to(p) > 900.0:
			continue
		for i in 2:
			var nah := INF
			if EINGANG.has(String(g.name)):
				nah = Vector2(p.x, p.z).distance_to(EINGANG[String(g.name)][1 if g.oben(i) else 0]) - 1.5
			else:
				var l := g.wagen(i).global_transform.affine_inverse() * p
				if absf(l.x) > 3.7 or absf(l.z) > 7.5:
					continue
				# Der Boden des Wagens steigt mit der Strecke, deshalb zählt die nächste Bank. Die Stirnseiten liegen gut 2 m dahinter
				for q: Array in WAGEN_BAENKE[_wagenart(g)]:
					nah = minf(nah, Vector2(maxf(absf(l.z - float(q[0])) - 2.2, 0.0), (l.y - float(q[1]) + 0.45) * 1.5).length())
			if nah < 3.0:
				var nm: Array = BERG_NAMEN[String(g.name)]
				if not g.in_betrieb():
					var h := g.betrieb()
					return {"art": Art.KEINE, "ort": p, "text": "%s: fährt von %s bis %s Uhr (T stellt die Uhr vor)" % [nm[0], _uhr(h.x * 3600.0), _uhr(h.y * 3600.0)]}
				return {"art": Art.BERG, "ort": p, "f": g, "wagen": i, "text": "%s nach %s: einsteigen" % [nm[0], nm[1] if g.oben(i) else nm[2]]}
	return {}


func _suche_bank(p: Vector3) -> Dictionary:
	var t: Tile = main.world.tile_at(p.x, p.z)
	if t == null or not (t.city.get("life", {}) is Dictionary):
		return {}
	if not _baenke.has(t.key):
		if _baenke.size() > 6:
			_baenke.clear()
		var r := []
		for f: Array in (t.city.get("life", {}) as Dictionary).get("furniture", []):
			if String(f[0]) == "bench":
				r.append([float(f[1]), float(f[2]), float(f[3])])
		_baenke[t.key] = r
	for b: Array in _baenke[t.key]:
		if absf(b[0] - p.x) < 1.6 and absf(b[1] - p.z) < 1.6 and Vector2(b[0] - p.x, b[1] - p.z).length() < 1.5:
			var y: float = main.world.height_at(b[0], b[1])
			if absf(y - p.y) < 1.0:
				return {"art": Art.BANK, "ort": Vector3(b[0], p.y, b[1]), "x": Transform3D(Basis(Vector3.UP, b[2]), Vector3(b[0], y, b[1])), "text": "auf die Bank setzen"}
	return {}


# --- Einsteigen --------------------------------------------------------------------------------------------------------

func einsteigen(a: Dictionary) -> void:
	if a.is_empty() or int(a["art"]) == Art.KEINE:
		return
	art = int(a["art"]) as Art
	fahrzeug = a.get("f")
	wunsch = false
	sicht = INNEN
	anzeige = {}
	_zurueck = w.global_position
	_ueber = 1.0
	nick = -0.05
	nick_aussen = -0.16
	gier_aussen = 0.6
	gier_vorn = 0.0
	match art:
		Art.BAHN:
			var t := fahrzeug as TramUnit
			t.mitfahrt = true
			bahn_besetzen(t)
			t.doors.fahrgast(true)
			_bahnplaetze(t)
		Art.BUS:
			(fahrzeug as BusCar).mitfahrt = true
			_busplaetze(fahrzeug as BusCar)
		Art.BERG:
			wagen = a["wagen"]
			var g := fahrzeug as Bergbahnen
			g.rufen(9.0)
			_wagenplaetze(g)
		Art.BANK:
			var x: Transform3D = a["x"]
			_bankgast = Node3D.new()
			main.add_child(_bankgast)
			_bankgast.global_transform = x
			plaetze = []
			for q: float in [0.0, -0.5, 0.5]:
				plaetze.append({"n": _bankgast, "p": Vector3(q, 0.46 + SITZHOEHE, -0.16), "g": 0.0})
	_trocken_an()
	w.aufsteigen()
	platz = _naechster(a)
	gier = float(plaetze[platz]["g"])
	main.cam_rig.ride(self)
	main.hud.can_enter = false
	main.hud.message({Art.BANK: "Eingabe: aufstehen · A D zur Seite rücken"}.get(art, "W A S D Platz wechseln · C Ansicht · Eingabe aussteigen") as String, 5.0)
	_melden()
	_folgen(0.0)


## Solange man drinsitzt, hält der Wagen den Regen ab. Bei der Bahn genügt ein Kasten je Wagenteil
func _trocken_an() -> void:
	if art == Art.BERG:
		var baenke: Array = WAGEN_BAENKE[_wagenart(fahrzeug as Bergbahnen)]
		var raum := AABB(Vector3(0.0, float(baenke[0][1]), float(baenke[0][0])), Vector3.ZERO)
		for b: Array in baenke:
			raum = raum.expand(Vector3(0.0, float(b[1]), float(b[0])))
		_trocken.append(Fahrgaeste.trocken((fahrzeug as Bergbahnen).wagen(wagen), AABB(raum.position - Vector3(1.1, 0.6, 1.2), raum.size + Vector3(2.2, 2.4, 2.4))))
	elif art != Art.BANK:
		for r: Array in _raeume(fahrzeug, wagen):
			_trocken.append(Fahrgaeste.trocken(r[0], (r[0] as MeshInstance3D).mesh.get_aabb()))


func _naechster(a: Dictionary) -> int:
	## Fensterplatz in der Nähe der Tür, durch die man gekommen ist
	var p := w.global_position
	if a.has("bei"):
		p = lage(a["bei"]) * Vector3(0.0, 1.5, float(a["z"]))
	var best := 0
	var best_d := INF
	for i in plaetze.size():
		var d := (lage(plaetze[i]["n"]) * (plaetze[i]["p"] as Vector3)).distance_to(p) + (4.0 if plaetze[i].get("steht", false) else 0.0) - 6.0 * float(plaetze[i].get("frei", 0.0))
		if d < best_d:
			best_d = d
			best = i
	return best


func _bahnplaetze(t: TramUnit) -> void:
	plaetze = []
	for r: Array in t.doors.raeume():
		var s: Array = r[2]
		var aussen := 0.0
		for i in s.size() / 4:
			aussen = maxf(aussen, absf(float(s[i * 4])))
		var belegt: Array = (r[1] as Node).get_meta("belegt", [])
		var augen: Array = []
		for i in s.size() / 4:
			augen.append([Vector3(float(s[i * 4]) + signf(float(s[i * 4])) * ANS_FENSTER, float(s[i * 4 + 1]) + 0.45 + SITZHOEHE, float(s[i * 4 + 2])), signf(float(s[i * 4 + 3]))])
		var frei := _ausblick(r[1] as MeshInstance3D, [r[1]], augen, "TramInner")
		for i in s.size() / 4:
			if absf(float(s[i * 4])) < aussen - 0.12 or i in belegt:
				continue
			var g := 0.0 if float(s[i * 4 + 3]) > 0.0 else PI
			plaetze.append({"n": r[0], "p": augen[i][0], "g": _zum_fenster(g, float(s[i * 4]), frei[i].y), "r": g, "frei": frei[i].x})
		for d: Dictionary in t.doors.tueren(r[0]):
			plaetze.append({"n": r[0], "p": Vector3(0.30, float(r[3]) + STEHHOEHE, float(d["z"])), "g": -PI * 0.5, "steht": true})


## Wie frei sieht man von jedem Augpunkt zum Fenster hinaus (x: 0..1), und unter welchem Winkel zur Sitzrichtung am besten (y)? Manche Sitze
## liegen neben einem Wandstück oder dem Gelenk. 39 Strahlen je Sitz gegen alles außer Glas, das Ergebnis bleibt am Netz und wird je Modell
## nur einmal gerechnet. augen: [[Augpunkt im Raum von mi, 1 = Blick nach vorn, −1 = nach hinten], …]
static func _ausblick(mi: Node3D, netze: Array, augen: Array, nur := "") -> PackedVector2Array:
	var merk: Mesh = (mi as MeshInstance3D).mesh if mi is MeshInstance3D else (netze[0] as MeshInstance3D).mesh
	if merk.has_meta("ausblick"):
		return merk.get_meta("ausblick")
	var r := PackedVector2Array()
	r.resize(augen.size())
	var ecken := PackedVector3Array()
	for q: MeshInstance3D in netze:
		var x := mi.global_transform.affine_inverse() * q.global_transform
		for i in q.mesh.get_surface_count():
			var m := q.mesh.surface_get_material(i)
			var nm := String(m.resource_name) if m else ""
			if nm.begins_with("Glas") or (nur != "" and nm != nur):
				continue
			var a := q.mesh.surface_get_arrays(i)
			var v: PackedVector3Array = x * (a[Mesh.ARRAY_VERTEX] as PackedVector3Array)
			for k in a[Mesh.ARRAY_INDEX] as PackedInt32Array:
				ecken.append(v[k])
	var tm := TriangleMesh.new()
	if ecken.is_empty() or not tm.create_from_faces(ecken):
		for i in r.size():
			r[i] = Vector2(0.5, 0.9)
		return r
	for i in r.size():
		var p: Vector3 = augen[i][0]
		var offen := PackedFloat32Array()
		for k in 13:
			var w_ := 0.30 + 0.15 * k
			var o := 0.0
			for hoch: float in [-0.35, -0.12, 0.10]:
				if tm.intersect_ray(p, Vector3(signf(p.x) * sin(w_), hoch, -float(augen[i][1]) * cos(w_))).is_empty():
					o += 1.0 / 3.0
			offen.append(o)
		# Bildfeld um jeden Winkel mitteln. Schräg nach vorn hat Vorrang: So bleibt am Rand etwas vom Wagen zu sehen
		for k in range(2, 11):
			var su := 0.0
			var ge := 0.0
			for d in range(-4, 5):
				if k + d >= 0 and k + d < 13:
					var g := 1.0 - absf(d) * 0.18
					su += offen[k + d] * g
					ge += g
			var wert := su / ge - 0.14 * absf(0.30 + 0.15 * k - 0.75)
			if wert > r[i].x:
				r[i] = Vector2(wert, 0.30 + 0.15 * k)
		if r[i].x <= 0.0:
			r[i].y = 0.9
	merk.set_meta("ausblick", r)
	return r


## Blickrichtung zum Fenster: g = Sitzrichtung (0 nach vorn, PI nach hinten), x = Seite des Wagens, winkel aus _ausblick()
static func _zum_fenster(g: float, x: float, winkel: float) -> float:
	return g - signf(x) * winkel * (1.0 if absf(g) < 1.0 else -1.0)


func _busplaetze(b: BusCar) -> void:
	plaetze = []
	for nm: String in BUS_SITZE:
		var n := b.model_root.find_child(nm, true, false) as Node3D
		if n == null:
			continue
		var belegt: Array = n.get_meta("belegt", [])
		var augen: Array = []
		for q: Vector3 in BUS_SITZE[nm]:
			augen.append([q + Vector3(signf(q.x) * ANS_FENSTER, SITZHOEHE, 0.02), 1.0])
		var netze := b.model_root.find_children("*", "MeshInstance3D", true, false).filter(func(m: MeshInstance3D) -> bool: return m.visible and m.mesh != null and not String(m.name).contains("Far"))
		var frei := _ausblick(n as MeshInstance3D, netze, augen)
		for i in augen.size():
			var x: float = (BUS_SITZE[nm][i] as Vector3).x
			if absf(x) < 0.8 or i in belegt:
				continue
			plaetze.append({"n": n, "p": augen[i][0], "g": _zum_fenster(0.0, x, frei[i].y), "r": 0.0, "frei": frei[i].x})
	for d: Array in b.tueren():
		plaetze.append({"n": d[0], "p": Vector3(0.25, 0.34 + STEHHOEHE, (d[1] as Vector3).z), "g": -PI * 0.5, "steht": true})


func _wagenplaetze(g: Bergbahnen) -> void:
	plaetze = []
	var n := g.wagen(wagen)
	var belegt: Array = n.get_meta("belegt", [])
	var baenke: Array = WAGEN_BAENKE[_wagenart(g)]
	var augen: Array = []
	for q: Array in baenke:
		for x: float in [-0.60, 0.60]:
			augen.append([Vector3(x, float(q[1]) + SITZHOEHE, float(q[0])), float(q[2])])
	# Zwischen den Scheiben stehen breite Pfosten: Jeder Platz blickt dorthin, wo am meisten Glas ist
	var netze := n.find_children("*_nah", "MeshInstance3D", true, false)
	var frei := PackedVector2Array()
	if netze.is_empty():
		frei.resize(augen.size())
		frei.fill(Vector2(0.5, 0.7))
	else:
		frei = _ausblick(n, netze, augen)
	for i in augen.size():
		if i / 2 * 3 + (i % 2) * 2 in belegt:
			continue
		var ri := 0.0 if float(augen[i][1]) > 0.0 else PI
		plaetze.append({"n": n, "p": augen[i][0], "g": _zum_fenster(ri, (augen[i][0] as Vector3).x, frei[i].y), "r": ri, "frei": frei[i].x})


# --- Lage für Kamera und Welt ---------------------------------------------------------------------------------------------

static func lage(n: Node3D) -> Transform3D:
	return n.get_global_transform_interpolated() if n.is_physics_interpolated_and_enabled() else n.global_transform


## Augpunkt und Blickrichtung ohne Neigung (die setzt CamRig). dreh: zusätzliche Drehung durch die Taste für den Blick zurück
func auge(dreh := 0.0) -> Transform3D:
	if sicht == VORN:
		return _vorn()
	var q: Dictionary = plaetze[platz]
	var x := lage(q["n"])
	var p: Vector3 = q["p"]
	if _ueber < 1.0:
		p = _von.lerp(p, smoothstep(0.0, 1.0, _ueber))
	if q.has("r"):
		# Wer sich im Sitz umdreht, rückt von der Lehne ab und richtet sich auf, sonst füllte die eigene Lehne das Bild
		var k := smoothstep(1.7, 2.6, absf(wrapf(gier + dreh - float(q["r"]), -PI, PI)))
		p += Vector3(-sin(float(q["r"])) * 0.20, 0.13, -cos(float(q["r"])) * 0.20) * k
	return Transform3D(x.basis.orthonormalized() * Basis(Vector3.UP, gier), x * p)


func _vorn() -> Transform3D:
	var p := Vector3.ZERO
	var x := Transform3D.IDENTITY
	var g := 0.0
	match art:
		Art.BAHN:
			var t := fahrzeug as TramUnit
			x = lage(t.bodies[0])
			p = Vector3(0.0, 2.05, -t.sec_half[0] + 0.25)
		Art.BUS:
			x = lage(fahrzeug as Node3D)
			p = Vector3(0.45, 2.0, -(fahrzeug as BusCar).front_ext + 0.75)
		Art.BERG:
			var berg := fahrzeug as Bergbahnen
			x = lage(berg.wagen(wagen))
			var b: Array = WAGEN_BAENKE[_wagenart(berg)]
			# talwärts schaut man zur anderen Stirnseite hinaus
			var auf := berg.oben(wagen) == berg.faehrt()
			# Die Schwebebahn hat in der Mitte der Stirnwand einen Pfosten, dort schaut man durch die rechte Scheibe
			p = Vector3((0.42 if auf else -0.42) if String(berg.name) == "Schwebebahn" else 0.0, float(b[0 if auf else b.size() - 1][1]) + 1.05, -4.7 if auf else 4.7)
			g = 0.0 if auf else PI
	return Transform3D(x.basis.orthonormalized() * Basis(Vector3.UP, g + gier_vorn), x * p)


## Maus und rechter Stick
func umsehen(dx: float, dy: float) -> void:
	match sicht:
		AUSSEN:
			gier_aussen = wrapf(gier_aussen + dx, -PI, PI)
			nick_aussen = clampf(nick_aussen + dy, -1.2, 0.35)
		VORN:
			gier_vorn = clampf(gier_vorn + dx, -1.9, 1.9)
			nick = clampf(nick + dy, -1.2, 1.2)
		_:
			gier = wrapf(gier + dx, -PI, PI)
			nick = clampf(nick + dy, -1.2, 1.2)


## Mitte des Fahrzeugs und Abstand der Außenkamera
func mitte() -> Array:
	match art:
		Art.BUS:
			return [lage(fahrzeug as Node3D).translated_local(Vector3(0, 1.9, 1.0)), 13.0]
		Art.BERG:
			var h := -1.6 if _wagenart(fahrzeug as Bergbahnen) == "sb_wagen" else 1.9
			return [lage((fahrzeug as Bergbahnen).wagen(wagen)).translated_local(Vector3(0, h, 0)), 14.0]
	return [lage(plaetze[platz]["n"]).translated_local(Vector3(0, 2.0, 0)), 15.0]


func _process(delta: float) -> void:
	_raeume_pflegen(delta)
	if art == Art.KEINE:
		return
	if not _fahrzeug_da():
		_notausstieg("Endstation")
		return
	_ueber = minf(_ueber + delta / 0.35, 1.0)
	_folgen(delta)
	_ablauf()
	if art == Art.KEINE:
		return
	_anz_t -= delta
	if _anz_t <= 0.0:
		_anz_t = 0.25
		_melden()


func _folgen(_delta: float) -> void:
	## Die ruhende Figur wandert mit, damit alles, was nach dem Spieler fragt, am richtigen Ort rechnet
	var a := lage(plaetze[platz]["n"]) * (plaetze[platz]["p"] as Vector3)
	w.global_position = a - Vector3(0, STEHHOEHE, 0)
	var v := Vector3.ZERO
	match art:
		Art.BAHN:
			var t := fahrzeug as TramUnit
			v = -(t.bodies[0] as Node3D).global_transform.basis.z * t.speed
		Art.BUS:
			v = (fahrzeug as BusCar).velocity()
	w.velocity = v


func _fahrzeug_da() -> bool:
	match art:
		Art.BAHN, Art.BUS, Art.BERG:
			return is_instance_valid(fahrzeug) and not (fahrzeug as Node).is_queued_for_deletion()
	return is_instance_valid(_bankgast)


# --- Ablauf während der Fahrt -------------------------------------------------------------------------------------------

func _ablauf() -> void:
	match art:
		Art.BAHN:
			var t := fahrzeug as TramUnit
			if t.dead:
				_notausstieg("Endstation, bitte aussteigen")
			elif wunsch and _offen():
				_aussteigen_jetzt()
		Art.BUS:
			var b := fahrzeug as BusCar
			if b.dead or (b.wrecked and b.speed < 0.3):
				_notausstieg("Der Bus endet hier")
			elif _offen() and (wunsch or b.line < 0 or b.next_stop >= b.stops.size() - 1):
				if not wunsch:
					main.hud.message("Endhaltestelle, bitte aussteigen", 4.0)
				_aussteigen_jetzt()
		Art.BERG:
			if wunsch and not (fahrzeug as Bergbahnen).faehrt() and (fahrzeug as Bergbahnen).ruf() < 0.0:
				_aussteigen_jetzt()


## Steht das Fahrzeug mit offenen Türen?
func _offen() -> bool:
	match art:
		Art.BAHN:
			var t := fahrzeug as TramUnit
			if t.speed > 0.05 or not t._at_stop:
				return false
			for b: Node3D in t.bodies:
				for d: Dictionary in t.doors.tueren(b):
					if float(d["k"]) > 0.8:
						return true
			return false
		Art.BUS:
			var bus := fahrzeug as BusCar
			return bus.speed < 0.05 and bus.door_open > 0.8
		Art.BERG:
			return not (fahrzeug as Bergbahnen).faehrt()
	return true


## Taste: sofort hinaus, wenn die Tür offen ist, sonst Halt anfordern (nochmals drücken nimmt den Wunsch zurück)
func aussteigen() -> void:
	if _offen():
		_aussteigen_jetzt()
		return
	wunsch = not wunsch
	main.hud.message(("Du steigst an der nächsten Station aus" if art == Art.BERG else "Halt angefordert") if wunsch else "Haltewunsch zurückgenommen", 2.5)
	_melden()


func _aussteigen_jetzt() -> void:
	var orte: Array = []             # [Weltpunkt in Höhe des Bodens, Blick]
	match art:
		Art.BAHN:
			var t := fahrzeug as TramUnit
			for b: Node3D in t.bodies:
				var x := b.global_transform
				for d: Dictionary in t.doors.tueren(b):
					if float(d["k"]) > 0.8:
						_neben(orte, x, Vector3(1.16 if t.sec_half[0] < 6.1 else 1.33, 0.25, float(d["z"])))
		Art.BUS:
			for d: Array in (fahrzeug as BusCar).tueren():
				_neben(orte, (d[0] as Node3D).global_transform, d[1] as Vector3 - Vector3(0, 0.25, 0))
		Art.BERG:
			var g := fahrzeug as Bergbahnen
			var x := g.wagen(wagen).global_transform
			if EINGANG.has(String(g.name)):
				var e: Vector2 = EINGANG[String(g.name)][1 if g.oben(wagen) else 0]
				for k in 9:
					var q := e + (Vector2.from_angle(TAU * k / 8.0) * 1.2 if k > 0 else Vector2.ZERO)
					orte.append([Vector3(q.x, main.world.height_at(q.x, q.y), q.y), 10.0 * k])
			else:
				for q: Array in WAGEN_BAENKE[_wagenart(g)]:
					for r: float in [1.9, 2.3, 2.7]:          # der Bahnsteig liegt bergwärts gesehen links
						orte.append([x * Vector3(-r, float(q[1]) - 0.45, float(q[0])), 0.0])
		Art.BANK:
			orte.append([_zurueck, 0.0])
	var ich := w.global_position
	orte.sort_custom(func(p: Array, q: Array) -> bool: return (p[0] as Vector3).distance_squared_to(ich) + float(p[1]) < (q[0] as Vector3).distance_squared_to(ich) + float(q[1]))
	for o: Array in orte:
		var p: Variant = main._stand(o[0], (o[0] as Vector3).y)
		if p != null and absf((p as Vector3).y - (o[0] as Vector3).y) < (0.75 if art == Art.BERG else 1.2):
			_absetzen(p as Vector3)
			return
	if art == Art.BANK:
		_absetzen(_zurueck)
		return
	main.hud.message("Hier ist kein Platz zum Aussteigen, an der nächsten Station wieder", 3.0)
	wunsch = true


func _neben(orte: Array, x: Transform3D, tuer: Vector3) -> void:
	## Stehplätze vor einer Tür: der nächste zuerst, seitlich versetzte und weiter entfernte dahinter. Hält der Bus auf der Fahrbahn statt
	## am Bord, sind es ein paar Schritte bis zum Gehweg. Auf der Straße steht der Fahrgast nur, wenn dort nichts frei ist
	for r: float in [0.75, 1.05, 1.5, 2.1, 2.9, 3.8]:
		for s: float in [0.0, 0.7, -0.7]:
			var p := x * (tuer + Vector3(r, 0.0, s))
			orte.append([p, r * 6.0 + absf(s) * 3.0 + (500.0 if w.fahrbahn(p) else 0.0)])


## Das Fahrzeug ist weg oder fährt nicht mehr weiter: auf den nächsten sicheren Boden
func _notausstieg(grund: String) -> void:
	main.hud.message(grund, 4.0)
	var ich := w.global_position
	for r: float in [2.4, 3.2, 4.5, 6.0, 8.0]:
		for k in 12:
			var d := Vector3(cos(TAU * k / 12.0), 0.0, sin(TAU * k / 12.0)) * r
			var p: Variant = main._stand(ich + d, ich.y - 0.3)
			if p != null:
				_absetzen(p as Vector3)
				return
	var sp: Array = main._spawn_point_near(Vector2(ich.x, ich.z))
	_absetzen(sp[0])


func _absetzen(p: Vector3) -> void:
	var von := main.cam_rig.cam.global_transform as Transform3D
	var hin := p - von.origin
	var yaw := atan2(-hin.x, -hin.z) if art != Art.BANK else _bankgast.global_rotation.y
	_loesen()
	w.absteigen(p, yaw)
	main.cam_rig.ride(null)


## Ohne Aussteigen beenden (Straßenwahl, main._board)
func abbrechen() -> void:
	if art == Art.KEINE:
		return
	_loesen()
	w.collision_layer = Walker.LAYER
	main.cam_rig.ride(null)


func _loesen() -> void:
	if art == Art.BAHN and is_instance_valid(fahrzeug):
		(fahrzeug as TramUnit).mitfahrt = false
		(fahrzeug as TramUnit).doors.fahrgast(false)
	elif art == Art.BUS and is_instance_valid(fahrzeug):
		(fahrzeug as BusCar).mitfahrt = false
	for t: Node3D in _trocken:
		if is_instance_valid(t):
			t.queue_free()
	_trocken.clear()
	if is_instance_valid(_bankgast):
		_bankgast.queue_free()
	_bankgast = null
	fahrzeug = null
	plaetze = []
	platz = 0
	art = Art.KEINE
	wunsch = false
	anzeige = {}


# --- Anzeige --------------------------------------------------------------------------------------------------------------

static func _uhr(s: float) -> String:
	return "%d:%02d" % [int(s / 3600.0), int(fmod(s, 3600.0) / 60.0)]


static func _wagenart(g: Bergbahnen) -> String:
	return String((g._plan.get("wagen", Bergbahnen.WAGEN_SB) as Dictionary)["datei"])


func _route(f: Object) -> Dictionary:
	if f is TramUnit:
		return main.trams.routes[(f as TramUnit).route] if (f as TramUnit).route >= 0 else {}
	return main.traffic.bus_routes[(f as BusCar).line] if (f as BusCar).line >= 0 else {}


func _linie(f: Object) -> String:
	return String(_route(f).get("ref", ""))


func _ziel(f: Object) -> String:
	return LedSign.clean_dest(String(_route(f).get("to", "Betriebsfahrt")))


## Haltestelle auf der Linie: [Name, Entfernung], steht = Fahrzeug hält gerade
func _naechste_halte(f: Object) -> Array:
	var st: Array = _route(f).get("stops", [])
	var s := (f as TramUnit).route_s if f is TramUnit else (f as BusCar).line_s
	var steht: bool = (f as TramUnit).boarding() if f is TramUnit else (f as BusCar).at_stop
	if f is BusCar:
		var i := (f as BusCar).next_stop
		return [String(st[i][3]), 0.0 if steht else maxf(float(st[i][0]) - s, 0.0), steht] if i < st.size() and (st[i] as Array).size() > 3 else ["", 0.0, steht]
	for i in st.size():
		var d := float(st[i][0]) - s
		if steht and absf(d) < 70.0 and (i + 1 >= st.size() or absf(float(st[i + 1][0]) - s) > absf(d)):
			return [String(st[i][3]), 0.0, true]
		if not steht and d > 12.0:
			return [String(st[i][3]), d, false]
	return ["", 0.0, steht]


func _melden() -> void:
	var a := {"linie": "", "ziel": "", "halt": "", "rest": "", "wunsch": wunsch, "hinweis": "Eingabe: an der nächsten Haltestelle aussteigen"}
	match art:
		Art.BAHN, Art.BUS:
			var h := _naechste_halte(fahrzeug)
			a["linie"] = _linie(fahrzeug)
			a["ziel"] = _ziel(fahrzeug)
			a["halt"] = String(h[0]) + ("ek" if String(h[0]).ends_with("biblioth") else "")          # in den Kartendaten abgeschnitten
			a["rest"] = "Halt" if h[2] else ("%d m" % (int(float(h[1]) / 10.0) * 10) if float(h[1]) > 0.0 else "")
			if _offen():
				a["hinweis"] = "Eingabe: aussteigen"
		Art.BERG:
			var g := fahrzeug as Bergbahnen
			var nm: Array = BERG_NAMEN[String(g.name)]
			var f := g.fortschritt()
			a["linie"] = nm[0]
			var hinauf := g.oben(wagen) == g.faehrt()
			a["ziel"] = nm[2] if hinauf else nm[1]
			a["halt"] = ("Bergstation" if hinauf else "Talstation") if g.faehrt() else ("Bergstation" if g.oben(wagen) else "Talstation")
			a["rest"] = "noch %d:%02d min" % [int(f.y / 60.0), int(f.y) % 60] if g.faehrt() else ("Abfahrt in %d s" % (int(g.ruf()) + 1) if g.ruf() >= 0.0 else "Halt")
			a["hinweis"] = "Eingabe: aussteigen" if not g.faehrt() else "Eingabe: in der Station aussteigen"
		Art.BANK:
			a["hinweis"] = "Eingabe: aufstehen"
	anzeige = a


# --- Fahrgäste ------------------------------------------------------------------------------------------------------------

## Räume eines Fahrzeugs: [Netz des Innenraums, Sitze für Fahrgaeste.sitze(), ihr Werkstoff]
static func _raeume(f: Object, welcher: int) -> Array:
	var r: Array = []
	if f is TramUnit:
		for q: Array in (f as TramUnit).doors.raeume():
			var mi := q[1] as MeshInstance3D
			var s: Array = q[2]
			var sitze: Array = []
			for i in s.size() / 4:
				sitze.append([Vector3(s[i * 4], s[i * 4 + 1], s[i * 4 + 2]), signf(float(s[i * 4 + 3])), 1.0])
			var stoff: Material = null
			for i in mi.mesh.get_surface_count():
				var m := mi.mesh.surface_get_material(i)
				if m and String(m.resource_name) == "TramInner":
					stoff = mi.get_surface_override_material(i)
			r.append([mi, sitze, stoff])
	elif f is BusCar:
		for nm: String in BUS_SITZE:
			var n := (f as BusCar).model_root.find_child(nm, true, false) as MeshInstance3D
			if n:
				var sitze: Array = []
				for i in (BUS_SITZE[nm] as Array).size():
					# Die Liste nennt die Mitte des Kissens, Sitzfläche 1,5 cm höher als in der Bahn
					sitze.append([(BUS_SITZE[nm][i] as Vector3) + Vector3(0.0, -0.455, 0.012), 1.0, 1.25 if i == 0 and nm != "Rear_Interior" else 1.0])
				r.append([n, sitze, Fahrgaeste.bus_stoff()])
	elif f is Bergbahnen:
		r.append([(f as Bergbahnen).wagen(welcher), [], null])
	return r


## Beim Mitfahren und schon beim Warten an der offenen Tür kommen die ausgearbeiteten Sitze und die guten Figuren, je Bild höchstens eine
func _raeume_pflegen(delta: float) -> void:
	var fz: Object = null
	var nr := wagen
	if art != Art.KEINE:
		if is_instance_valid(fahrzeug):
			fz = fahrzeug
	elif w.active:
		for id: StringName in angebote:
			var f: Variant = (angebote[id] as Dictionary).get("f")
			if is_instance_valid(f):
				fz = f
				nr = int((angebote[id] as Dictionary).get("wagen", 0))
		if fz == null and is_instance_valid(_gepflegt) and not (_gepflegt as Node).is_queued_for_deletion():
			# gerade ausgestiegen: Der Wagen steht noch vor einem
			var wo := (_gepflegt as TramUnit).bodies[0] as Node3D if _gepflegt is TramUnit else _gepflegt as Node3D
			if wo.global_position.distance_to(w.global_position) < 45.0:
				fz = _gepflegt
				nr = _gepflegt_nr
	if fz != _gepflegt or nr != _gepflegt_nr:
		if is_instance_valid(_gepflegt):
			for r: Array in _raeume(_gepflegt, _gepflegt_nr):
				if r[0] is MeshInstance3D:
					Fahrgaeste.sitze(r[0], [], null)
				var g := (r[0] as Node).get_node_or_null("Gäste") as Fahrgaeste
				if g:
					g.raeumen()
		_gepflegt = fz
		_gepflegt_nr = nr
		_neu = _raeume(fz, nr) if fz else []
		for r: Array in _neu:
			if r[0] is MeshInstance3D:
				Fahrgaeste.sitze(r[0], r[1], r[2])
	var auge_: Vector3 = main.cam_rig.cam.global_position if art != Art.KEINE else w.global_position + Vector3(0.0, 1.6, 0.0)
	var gaeste: Array[Fahrgaeste] = []
	var frei := Fahrgaeste.HOECHSTENS
	for r: Array in _neu:
		var g := (r[0] as Node).get_node_or_null("Gäste") as Fahrgaeste if is_instance_valid(r[0]) else null
		if g:
			gaeste.append(g)
			frei -= g.anzahl_fein()
	if frei <= 0:
		# Alle acht sind vergeben. Sitzt jemand in einfacher Form deutlich näher als die fernste gute Figur, tauschen die beiden
		var nah := INF
		var weit := 0.0
		var wer: Fahrgaeste = null
		for g: Fahrgaeste in gaeste:
			var s := g.spanne(auge_)
			if s.x >= 0.0:
				nah = minf(nah, s.x)
			if s.y > weit:
				weit = s.y
				wer = g
		if wer and weit > nah + 0.6:
			wer.fernste_weg(auge_)
			frei += 1
	var neue := false
	for g: Fahrgaeste in gaeste:
		if not neue:
			neue = g.pflegen(auge_, frei)
		g.bewegen(delta, auge_)


## Wie voll ist es um diese Uhrzeit?
static func _fuelle() -> float:
	var h := Timetable.hours
	if h < 5.0 or h >= 22.5:
		return 0.12
	return 0.45 if (h > 6.5 and h < 9.0) or (h > 15.0 and h < 18.5) else 0.30


static func bahn_besetzen(t: TramUnit) -> void:
	var nr := 0
	for r: Array in t.doors.raeume():
		nr += 1
		var innen := r[1] as Node3D
		if innen.has_meta("belegt"):
			continue
		var rng := RandomNumberGenerator.new()
		rng.seed = t.get_instance_id() + nr
		var belegt: Array = []
		var sitze: Array = []
		var s: Array = r[2]
		for i in s.size() / 4:
			if rng.randf() > _fuelle():
				continue
			belegt.append(i)
			var vor := float(s[i * 4 + 3])
			sitze.append([Vector3(float(s[i * 4]), float(s[i * 4 + 1]) + 0.455, float(s[i * 4 + 2]) + 0.10 * vor), PI if vor > 0.0 else 0.0])
		innen.set_meta("belegt", belegt)
		if not sitze.is_empty():
			Fahrgaeste.neu(innen, sitze, nr + int(t.get_instance_id() % 97), 60.0, 0.085)


static func bus_besetzen(b: BusCar) -> void:
	for nm: String in BUS_SITZE:
		var n := b.model_root.find_child(nm, true, false) as Node3D
		if n == null:
			continue
		var belegt: Array = []
		var sitze: Array = []
		var rng := RandomNumberGenerator.new()
		rng.seed = b.uid * 31 + nm.length()
		for i in (BUS_SITZE[nm] as Array).size():
			var fahrer := i == 0 and nm != "Rear_Interior"
			if not fahrer and rng.randf() > _fuelle():
				continue
			belegt.append(i)
			sitze.append([(BUS_SITZE[nm][i] as Vector3) + Vector3(0, 0, 0.08), PI, fahrer])
		n.set_meta("belegt", belegt)
		if not sitze.is_empty():
			Fahrgaeste.neu(n, sitze, b.uid + nm.length(), 45.0, 0.03)


static func wagen_besetzen(n: Node3D, datei: String, nr: int) -> Node3D:
	var rng := RandomNumberGenerator.new()
	rng.seed = datei.hash() + nr
	var belegt: Array = []
	var sitze: Array = []
	var baenke: Array = WAGEN_BAENKE[datei]
	for i in baenke.size():
		for k in 3:
			if rng.randf() > 0.22:
				continue
			belegt.append(i * 3 + k)
			var auf := int(baenke[i][2]) > 0
			sitze.append([Vector3(-0.60 + 0.60 * k, float(baenke[i][1]) + 0.01, float(baenke[i][0]) + (0.10 if auf else -0.10)), PI if auf else 0.0])
	n.set_meta("belegt", belegt)
	return Fahrgaeste.neu(n, sitze, nr + datei.length(), 48.0, 0.12)          # die Banklehne ist dünn, dahinter sitzt gleich der Nächste
