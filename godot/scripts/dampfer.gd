class_name Dampfer
extends Node
## Die Weiße Flotte erleben: an Bord gehen, auf den Decks umhergehen, nach Fahrplan mitfahren, das Ruder übernehmen, anlegen, aussteigen.
##
## Kind von Boats: So stellt Boats zuerst das Schiff, dann setzt dieser Knoten Figur und Kamera darauf, und erst danach rechnen Figur und
## Bild. An Bord ruht die Physik der Figur, ihr Ort steht in Schiffskoordinaten (ort) und wandert mit; gelaufen wird auf der Deckskarte
## (dampfer_deck.gd). Weil die Figur mitwandert, laden Welt, Verkehr und Karte weiter um den Spieler herum (main._process, focus).
## Die übrige Flotte bleibt eine reine Funktion der Uhrzeit. Nur das Schiff des Spielers bekommt b["eigen"], und nach dem Verlassen führt
## b["rueck"] es sichtbar zurück an seinen Liegeplatz (boats.rueckweg).

enum {LAND, GANG, DECK, STEUER}
enum Blick {NAH, WEIT, ICH, AUSSEN}

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const HALTE := {"blasewitz": "Blasewitz", "loschwitz": "Loschwitz", "pillnitz": "Pillnitz", "pillnitz2": "Pillnitz", "radebeul": "Radebeul", "ost": "Pirna", "west": "Meißen"}
const BLICK_DECK := ["An Deck", "An Deck, weiter weg", "Aus den Augen", "Schiff von außen"]
const BLICK_RUDER := ["Steuerstand", "Über der Brücke", "Schiff von außen", "Am Bug"]
const KLANG := "res://assets/audio/schiff/"
const VORLAUF := 20.0            # Zeitraffer an Bord (Taste T), Vielfaches der wirklichen Zeit

var main: Node
var boats: Boats
var w: Walker
var rig: CamRig
var zustand := LAND
var b: Dictionary = {}           # Schiff, auf dem der Spieler ist
var deck: DampferDeck
var fahrt: DampferFahrt          # gesetzt, solange das Schiff von Hand geführt wird oder an einem selbst angelaufenen Steg liegt
var ort := Vector3.ZERO          # Stand der Figur in Schiffskoordinaten
var aktion := {}                 # was die Eingabetaste gerade tut: {text, tun}
var anzeige: DampferAnzeige
var blick := Blick.NAH
var blick_ruder := 0
var test_ruder := NAN            # Prüflauf: Ruderlage statt Tasten
var meldung := ""

var _v := Vector2.ZERO           # Gehgeschwindigkeit über Deck, in Schiffskoordinaten
var _y := 0.0                    # geglättete Standhöhe
var _gang: Array = []            # Wegpunkte beim An- und Vonbordgehen
var _gang_ende := Callable()
var _tor := {}                   # laufender Übergang {nach, t, art, von}
var _tor_sperre := 0.0
var _tor_nach := Vector3.INF     # Ausgang des letzten Tors: erst weggehen, dann wirkt es wieder
var _gier_alt := 0.0
var _liegt := ""                 # selbst angelaufener Steg
var _anlegen := {}               # laufendes Anlegemanöver (Abschnitt für boats)
var _an_halt := ""
var _anker := {}                 # erreichbarer freier Steg {halt, lage}
var _such := 0.0
var _gleit := 0.0
var _gleit_von := Transform3D()
var _gleit_fov := 60.0
var _cam_d := 3.0
var _ball: SphereShape3D
var _blende: ColorRect
var _verlassen := {}             # {b, t}: Schiff liegt nach dem Aussteigen noch kurz am Steg
var _klang := {}
var _pfiff: GPUParticles3D
var _pfiff_t := 0.0
var _angesagt := ""
var _dienst := false
var _stoss_t := 0.0
var _erlebnisse: GDScript        # gemeinsame Liste der Angebote, falls vorhanden (erlebnisse.gd)
var _angebot := {}
var _maschine: DampferMaschine
var _trocken: Array = []         # Kästen, in denen es nicht regnet


func setup(m: Node, bo: Boats) -> void:
	main = m
	boats = bo
	w = m.walker
	rig = m.cam_rig
	process_mode = Node.PROCESS_MODE_PAUSABLE
	DampferFahrt._hoehen = boats.bruecken
	var ebene := CanvasLayer.new()
	ebene.layer = 6
	add_child(ebene)
	_blende = ColorRect.new()
	_blende.color = Color(0.0, 0.0, 0.0, 0.0)
	_blende.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_blende.visible = false
	ebene.add_child(_blende)
	_blende.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	anzeige = DampferAnzeige.new()
	anzeige.dampfer = self
	ebene.add_child(anzeige)
	if ResourceLoader.exists("res://scripts/erlebnisse.gd"):
		_erlebnisse = load("res://scripts/erlebnisse.gd")
		for s: Dictionary in boats.boats:
			_erlebnisse.call("anmelden", StringName("schiff_" + String(s["key"])), {"ort": _steg_ort.bind(s), "reichweite": 5.0, "text": _steg_text.bind(s),
				"start": func(_m: Node) -> void: an_bord(s), "ende": func(_m: Node) -> void: _von_aussen_beenden(),
				"abbruch": func(_m: Node) -> void: abbrechen(), "aktiv": aktiv,
				# leer: An Bord zeigt die eigene Anzeige alles Nötige, die Tafel der Liste entfällt
				"anzeige": func() -> Dictionary: return {}})


## „Beenden“ aus der gemeinsamen Liste: aussteigen geht nur am Steg, mitten im Fluss bleibt der Fahrgast an Bord
func _von_aussen_beenden() -> void:
	if zustand == DECK and bool(b["jetzt"]["fest"]):
		von_bord()
	elif zustand != LAND:
		_sagen("Aussteigen geht erst am nächsten Anleger", 2.5)


func aktiv() -> bool:
	return zustand != LAND


## Tempo der Uhr für die Tasten T und G (main.gd): an Bord ein Zeitraffer, bei dem man die Fahrt noch sieht, sonst wie immer
func zeitschritt(delta: float) -> float:
	if zustand == LAND:
		return delta * 1.2
	return 0.0 if fahrt != null else delta * VORLAUF / 3600.0      # am Ruder läuft die Zeit für alle gleich


# --- An Land: welches Schiff liegt hier? ------------------------------------------------------------------------------

func _schiff_da(s: Dictionary) -> bool:
	return s["node"] != null and s.has("jetzt") and bool(s["jetzt"]["fest"]) and (not s.has("eigen") or _verlassen.get("b") == s)


## Punkt auf dem Ponton vor dem Eingang, in Schiffskoordinaten
func _steg_lokal(s: Dictionary) -> Vector3:
	var d: Dictionary = s["d"]
	var n: Node3D = s["node"]
	var halt := String(s["jetzt"].get("halt", ""))
	var seite := 1.0
	if halt != "":
		seite = signf((n.global_transform.affine_inverse() * boats.ponton(halt).origin).x)
	return Vector3(seite * (float(d["einstieg"][1]) + 1.1), (0.98 if halt == "" or halt.is_valid_int() else 1.58) - float(d.get("hub", 0.0)), float(d["einstieg"][0]) - float(d["laenge"]) * 0.5)


func _steg_ort(s: Dictionary) -> Vector3:
	if not _schiff_da(s):
		return Vector3.INF                    # gerade nirgends
	return (s["node"] as Node3D).global_transform * _steg_lokal(s)


func _steg_text(s: Dictionary) -> String:
	if zustand != LAND or not _schiff_da(s):
		return ""
	var t := boats.tageszeit()
	var ab := boats.naechste_abfahrt(s, t)
	var nm := String(s["d"]["name"])
	if ab < INF:
		var h := boats.naechster_halt(s, ab + 1.0)
		if not h.is_empty() and ab - t < 7200.0:
			return "%s: an Bord gehen (ab %s nach %s)" % [nm, uhr(ab), halt_name(h["halt"])]
	return "%s: an Bord gehen" % nm


static func uhr(s: float) -> String:
	return "%d:%02d" % [int(s / 3600.0) % 24, int(fmod(s, 3600.0) / 60.0)]


static func halt_name(h: String) -> String:
	return HALTE.get(h, "Terrassenufer")


# --- Eingabe ----------------------------------------------------------------------------------------------------------

## Aus main._foot_input, vor allem anderen. true = Tasten sind hier verbraucht
func eingabe(delta: float) -> bool:
	var pad: bool = main._pad_last and not Input.get_connected_joypads().is_empty()
	if taste_test:
		taste_test = false
		return _taste_gedrueckt()
	var taste := Input.is_action_just_pressed("leave_car") or (pad and Input.is_action_just_released("camera"))
	if zustand == LAND:
		if _erlebnisse == null:
			_such -= delta
			if _such <= 0.0:
				_such = 0.15
				_angebot = _suchen() if main.on_foot() else {}
			if not _angebot.is_empty() and taste and not main.hud.can_enter:
				an_bord(_angebot["b"])
				return true
		return false
	main.hud.can_enter = false
	if zustand == GANG or not _tor.is_empty():
		return true
	if (Input.is_action_just_pressed("camera") and not pad) or (pad and Input.is_action_just_pressed("walk_jump")):
		_kamera_weiter()
	if Input.is_action_just_pressed("horn") or (Input.is_action_just_pressed("walk_jump") and not pad and zustand == STEUER):
		if zustand == STEUER:
			pfeife()
	if Input.is_action_just_pressed("call_taxi") and not Input.is_action_pressed("look_back"):
		_sagen("Erst an Land gehen, dann das Taxi rufen", 2.5)
	if Input.is_action_just_pressed("walk_figure") and zustand == DECK:
		w.set_figure(w.figure() + 1)
		GameSettings.figure = w.figure()
		GameSettings.save_settings()
	if zustand == STEUER:
		if Input.is_action_just_pressed("walk_fwd"):
			telegraf(1)
		elif Input.is_action_just_pressed("walk_back"):
			telegraf(-1)
	if taste:
		_taste_gedrueckt()
	return true


var taste_test := false          # Prüflauf: die Eingabetaste, als wäre sie gerade gedrückt worden


func _taste_gedrueckt() -> bool:
	if zustand == LAND:
		if _angebot.is_empty():
			return false
		an_bord(_angebot["b"])
	elif aktion.has("tun"):
		(aktion["tun"] as Callable).call()
	elif zustand == DECK:
		_sagen(_wohin(), 3.5)
	return true


func _suchen() -> Dictionary:
	var p := w.global_position
	for s: Dictionary in boats.boats:
		if not _schiff_da(s) or (s["node"] as Node3D).global_position.distance_to(p) > 60.0:
			continue
		var o := _steg_ort(s)
		if Vector2(o.x - p.x, o.z - p.z).length() < 5.0 and absf(o.y - p.y) < 2.5:
			DampferGaeste.neu(s)                           # schon vom Steg aus sind die Gäste an der Reling nahe
			return {"b": s, "text": _steg_text(s)}
	return {}


func _sagen(t: String, secs: float) -> void:
	meldung = t
	main.hud.message(t, secs)


func _wohin() -> String:
	if bool(b["jetzt"]["fest"]):
		return "Zum Aussteigen am Eingang, zum Steuern am Ruder die Eingabetaste drücken"
	return "Unterwegs. Am Ruder übernimmt die Eingabetaste das Steuer"


# --- An Bord und von Bord ---------------------------------------------------------------------------------------------

func an_bord(s: Dictionary) -> void:
	if zustand != LAND or not _schiff_da(s) or not main.on_foot():
		return
	deck = DampferDeck.fuer(s["key"])
	if deck == null:
		return
	b = s
	if not _verlassen.is_empty() and _verlassen["b"] == s:
		_verlassen = {}
	var n: Node3D = b["node"]
	deck.koerper_aus(n)
	_maschine = DampferMaschine.neu(b)
	DampferGaeste.neu(b)
	_trocken_an()
	(b["koerper"] as StaticBody3D).collision_layer = 0          # sonst stünde die Kamera in den groben Kästen für die Autos
	w.set_physics_process(false)
	w.collision_layer = 0
	w.on_road = false
	w.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	w._air = 0.0
	w._wade = 0.0
	_gleit_start()
	rig.set_process(false)
	blick = clampi(rig.walk_mode, 0, 2)
	_gier_alt = _gier()
	ort = n.global_transform.affine_inverse() * w.global_position
	_y = ort.y
	_v = Vector2.ZERO
	_tor = {}
	_tor_nach = Vector3.INF
	_angesagt = ""
	_klang_an()
	var steg := _steg_lokal(b)
	var innen := _eingang(steg)
	zustand = GANG
	_gang = [steg, innen]
	_gang_ende = func() -> void:
		zustand = DECK
		_sagen("Willkommen auf der %s · W A S D gehen · C Ansicht · T Zeitraffer" % b["d"]["name"], 6.0)
	aktion = {}


## Unter dem Zeltdach und unter Deck regnet es nicht. Solche Räume meldet man als Kasten in der Gruppe „trocken“ (Ursprung = Mitte)
func _trocken_an() -> void:
	var d: Dictionary = b["d"]
	var halb := float(d["laenge"]) * 0.5
	var breit := float(d["rumpfbreite"])
	var oben: Array = d["oberdeck"] if d.get("oberdeck") is Array else []          # Glattdecker haben keins
	var daecher: Array = []
	# zwei Höhen: Hauptdeck und Oberdeck; gemessen wird mittschiffs, wo über Kopfhöhe etwas ist
	for lage: Vector2 in [Vector2(2.6, 4.2), Vector2(float(oben[2]) + 1.3 if oben.size() > 2 else 0.0, float(oben[2]) + 3.2 if oben.size() > 2 else 0.0)]:
		if lage.x <= 0.0:
			continue
		var boden := lage.x - 1.0 if lage.x < 2.7 else lage.x - 1.3
		var von := INF
		for i in int(halb * 2.0) + 1:
			var z := float(i) - halb
			var dach := i < int(halb * 2.0) and deck.sicht(Vector3(0.6, lage.x, z), Vector3(0.6, lage.y, z)) < 0.99
			if dach and von == INF:
				von = z
			elif not dach and von != INF:
				if z - von > 3.0:
					var t := Node3D.new()
					t.add_to_group("trocken")
					var hoch := 2.7
					t.transform = Transform3D(Basis.from_scale(Vector3(breit, hoch, z - von)), Vector3(0.0, lage.x + 0.25, (von + z - 1.0) * 0.5))
					(b["node"] as Node3D).add_child(t)
					_trocken.append(t)
					daecher.append(Vector4(von - 0.5, z - 0.5, boden + 0.7, breit * 0.5))
				von = INF
	# Auch der Deckboden darunter bleibt trocken, sonst stehen unter dem Zeltdach Pfützen
	SteamerModel.ueberdacht(b["key"], daecher)


## Erster Stand an Deck hinter dem Eingang auf der Seite des Stegs
func _eingang(steg: Vector3) -> Vector3:
	return deck.nahe(Vector3(signf(steg.x) * (absf(steg.x) - 1.5), 1.7, steg.z), 3.0, 1.1)


func von_bord() -> void:
	var steg := _steg_lokal(b)
	var p: Variant = null
	var n: Node3D = b["node"]
	for o: Vector3 in [Vector3.ZERO, Vector3(0.6, 0, 0), Vector3(0, 0, 1.2), Vector3(0, 0, -1.2), Vector3(0.6, 0, 2.2), Vector3(0.6, 0, -2.2), Vector3(1.6, 0, 0), Vector3(-0.3, 0, 0)]:
		var q := n.global_transform * (steg + Vector3(o.x * signf(steg.x), 0.0, o.z))
		p = main._stand(q, q.y)
		if p != null:
			break
	if p == null:
		_sagen("Der Steg ist noch nicht frei, gleich noch einmal", 2.5)
		return
	var ziel: Vector3 = p
	zustand = GANG
	aktion = {}
	_gang = [_eingang(steg), n.global_transform.affine_inverse() * ziel]
	_gang_ende = func() -> void: _an_land(ziel)


func _an_land(p: Vector3) -> void:
	var s := b
	var yaw := w._yaw
	if s.has("eigen"):
		# selbst angelegt: Das Schiff bleibt noch eine Weile am Steg und fährt dann heim
		var ruhe: Dictionary = (s["jetzt"] as Dictionary).duplicate()
		s["eigen"] = func(_t: float, _d: float) -> Dictionary: return ruhe.duplicate()
		_verlassen = {"b": s, "t": 40.0}
	_loesen()
	w.start(p, yaw)
	rig.walk_mode = mini(blick, 2)
	_sagen("Wieder an Land", 2.0)


## Figur, Kamera und Schiff wieder in den gewöhnlichen Zustand. Der Aufrufer stellt die Figur danach auf festen Boden
func _loesen() -> void:
	var n: Variant = b.get("node")
	if n is Node3D:
		(b["koerper"] as StaticBody3D).collision_layer = 1
		_fuehrer_zeigen(true)
	if is_instance_valid(_maschine):
		_maschine.queue_free()
	_maschine = null
	for q: Node in _trocken:
		if is_instance_valid(q):
			q.queue_free()
	_trocken.clear()
	for k: String in _klang:
		if is_instance_valid(_klang[k]):
			(_klang[k] as Node).queue_free()
	_klang = {}
	_pfiff = null
	w.collision_layer = Walker.LAYER
	w.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_INHERIT
	w.set_ghost(false)
	rig.set_process(true)
	rig._glide = 1.0                 # von hier gleitet die Kamera zur Figur oder zum Wagen
	rig._glide_from = rig.cam.global_transform
	rig._glide_fov = rig.cam.fov
	zustand = LAND
	b = {}
	deck = null
	fahrt = null
	_tor = {}
	_gang = []
	_anlegen = {}
	_anker = {}
	aktion = {}
	_angebot = {}
	_blende.visible = false
	boats.hindernis = {}


## Ohne Aussteigen beenden (Straßenwahl, main._board): Das Schiff gehört wieder dem Fahrplan
func abbrechen() -> void:
	if zustand == LAND:
		return
	var s := b
	_loesen()
	for k: String in ["eigen", "rueck", "verzug", "takt"]:
		s.erase(k)


func _gier() -> float:
	var f := -(b["node"] as Node3D).global_basis.z
	return atan2(-f.x, -f.z)


# --- Bild für Bild ----------------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	_nachlauf(delta)
	_abfahrtspfiff()
	if zustand == LAND:
		return
	if b["node"] == null:
		# das Schiff ist entladen worden (sollte nie geschehen, solange jemand an Bord ist)
		var p := w.global_position
		_loesen()
		var sp: Array = main._spawn_point_near(Vector2(p.x, p.z))
		w.start(sp[0], 0.0)
		return
	var n: Node3D = b["node"]
	# Das Schiff dreht sich unter den Füßen: Figur und Blick drehen mit
	var g := _gier()
	var dg := angle_difference(_gier_alt, g)
	_gier_alt = g
	w._yaw = wrapf(w._yaw + dg, -PI, PI)
	rig.walk_yaw = wrapf(rig.walk_yaw + dg, -PI, PI)
	match zustand:
		GANG:
			_gehen_gang(delta)
			if zustand == LAND:
				return
		DECK:
			_gehen(delta)
		STEUER:
			_am_ruder()
	_tor_schritt(delta)
	_y = lerpf(_y, ort.y, 1.0 - exp(-12.0 * delta))
	if absf(_y - ort.y) > 1.2:
		_y = ort.y
	w.global_position = n.global_transform * Vector3(ort.x, _y, ort.z)
	var welt := n.global_basis * Vector3(_v.x, 0.0, _v.y)
	w.velocity = Vector3(welt.x, 0.0, welt.z)
	w._air = 0.0
	_fahrplan()
	_aktion_suchen(delta)
	_klang_schritt(delta)
	if is_instance_valid(_maschine):
		_maschine.schritt(float(b["wheel"]), ort)
	_kamera(delta)


func _gehen(delta: float) -> void:
	if not _tor.is_empty():
		return
	var wunsch := w._wish()                       # Weltrichtung aus Tasten und Kamera
	var n: Node3D = b["node"]
	var l := n.global_basis.inverse() * Vector3(wunsch.x, 0.0, wunsch.y)
	var ziel := Vector2(l.x, l.z).limit_length(1.0) * (Walker.V_RUN * 0.8 if w.run else Walker.V_WALK)
	_v = _v.move_toward(ziel, (11.0 if ziel.length() > _v.length() else 15.0) * delta)
	var vor := ort
	if _v.length() > 0.01:
		ort = deck.schritt(ort, _v * minf(delta, 0.1), b["steher"] if bool(b["jetzt"].get("gaeste", b["jetzt"]["dienst"])) else [])
	var weg := Vector2(ort.x - vor.x, ort.z - vor.z)
	w.speed = weg.length() / maxf(delta, 0.001)
	if weg.length() < _v.length() * delta * 0.3:
		_v *= 0.8
	_tor_sperre = maxf(_tor_sperre - delta, 0.0)
	# Nach einem Übergang wirkt dasselbe Tor erst wieder, wenn man ein Stück weg war, losgelassen hat oder deutlich umkehrt
	if _tor_nach.is_finite() and (ort.distance_to(_tor_nach) > 0.75 or (ziel == Vector2.ZERO and _tor_sperre <= 0.0)):
		_tor_nach = Vector3.INF
	if _tor_sperre > 0.0 or ziel == Vector2.ZERO:
		return
	for t: Dictionary in deck.tore:
		if String(t["art"]) == "bruecke":
			continue
		for r: Array in [[t["a"], t["b"]], [t["b"], t["a"]]]:
			var von: Vector3 = r[0]
			var nach: Vector3 = r[1]
			if absf(von.y - ort.y) > 0.6 or Vector2(von.x - ort.x, von.z - ort.z).length() > 0.6:
				continue
			var hin := Vector2(nach.x - von.x, nach.z - von.z)
			var zu := ziel.normalized().dot(hin.normalized()) if hin.length() >= 0.35 else 0.0
			if zu > (0.75 if _tor_nach.is_finite() else 0.4) or (hin.length() < 0.35 and not _tor_nach.is_finite()):
				durch_tor(nach, t["art"])
				return


func durch_tor(nach: Vector3, art: String) -> void:
	_tor = {"von": ort, "nach": nach, "art": art, "t": 0.0, "blende": art != "schritt"}
	_v = Vector2.ZERO


func _tor_schritt(delta: float) -> void:
	if _tor.is_empty():
		return
	var t := float(_tor["t"]) + delta
	_tor["t"] = t
	var von: Vector3 = _tor["von"]
	var nach: Vector3 = _tor["nach"]
	if _tor["blende"]:
		_blende.visible = true
		if t < 0.18:
			_blende.color.a = t / 0.18
			return
		if ort != nach:
			ort = nach
			_y = nach.y
			_gleit = 0.0
			_cam_d = 1.0
			return
		_blende.color.a = clampf(1.0 - (t - 0.26) / 0.24, 0.0, 1.0)
		if t < 0.5:
			return
		_blende.visible = false
	else:
		var weg := Vector2(nach.x - von.x, nach.z - von.z)
		var f := clampf(t * 1.6 / maxf(weg.length(), 0.3), 0.0, 1.0)
		ort = von.lerp(nach, f)
		_v = weg.normalized() * 1.5
		w.speed = 1.5
		if f < 1.0:
			return
	ort = nach
	_tor = {}
	_tor_nach = nach
	_tor_sperre = 0.25


func _gehen_gang(delta: float) -> void:
	var z: Vector3 = _gang[0]
	var d := Vector2(z.x - ort.x, z.z - ort.z)
	var s := 1.7 * delta
	if d.length() <= s:
		ort = z
		_gang.pop_front()
		if _gang.is_empty():
			_v = Vector2.ZERO
			_gang_ende.call()
		return
	var alt := d.length()
	ort.x += d.x / alt * s
	ort.z += d.y / alt * s
	ort.y = move_toward(ort.y, z.y, absf(z.y - ort.y) * clampf(s / alt * 1.6, 0.0, 1.0))
	_v = d / alt * 1.7
	w.speed = 1.7


# --- Eingabetaste: was geht hier? -------------------------------------------------------------------------------------

func _ruder_ort() -> Vector3:
	var d: Dictionary = b["d"]
	return SteamerModel.ort(d, d["fuehrer"])


func _aktion_suchen(delta: float) -> void:
	_such -= delta
	if _such > 0.0 or zustand == GANG or not _tor.is_empty():
		return
	_such = 0.1
	aktion = {}
	var l: Dictionary = b["jetzt"]
	if zustand == STEUER:
		_anker = {} if l["fest"] or not _anlegen.is_empty() else _steg_suchen()
		if not _anlegen.is_empty():
			aktion = {"text": "Das Schiff legt an"}
		elif l["fest"]:
			aktion = {"text": "Ruder verlassen", "tun": ruder_verlassen}
		elif not _anker.is_empty() and not _anker.has("grund"):
			aktion = {"text": "Anlegen: " + String(_anker["name"]), "tun": anlegen}
		else:
			aktion = {"text": "Ruder abgeben, das Schiff fährt heim", "tun": ruder_verlassen}
		return
	var r := _ruder_ort()
	if Vector2(r.x - ort.x, r.z - ort.z).length() < 1.75 and absf(r.y - ort.y) < 0.9:
		aktion = {"text": "Ruder übernehmen", "tun": ruder_uebernehmen}
		return
	if l["fest"]:
		var e := _eingang(_steg_lokal(b))
		if ort.distance_to(e) < 2.6:
			aktion = {"text": "an Land gehen", "tun": von_bord}
			return
	for t: Dictionary in deck.tore:
		if String(t["art"]) != "bruecke":
			continue
		if ort.distance_to(t["a"]) < 1.7:
			aktion = {"text": "hinauf zur Brücke", "tun": durch_tor.bind(t["b"], "bruecke")}
		elif ort.distance_to(t["b"]) < 1.3:
			aktion = {"text": "hinunter zur Maschine", "tun": durch_tor.bind(t["a"], "bruecke")}


# --- Fahrplan ---------------------------------------------------------------------------------------------------------

func _fahrplan() -> void:
	## Ansagen, und kein Schiff fährt mit dem Spieler über den Kartenrand
	if fahrt != null or b.has("rueck") or b.has("eigen"):
		return
	var l: Dictionary = b["jetzt"]
	if not l["fest"] and (float(l["s"]) > boats.karte.y - 700.0 or float(l["s"]) < boats.karte.x + 700.0):
		boats.rueckweg(b, l, boats.tageszeit())
		_sagen("Die Fahrt geht über den Kartenrand hinaus: Das Schiff wendet und fährt zurück nach Dresden", 6.0)
		return
	var h := naechster()
	if not l["fest"] and not h.is_empty() and _angesagt != String(h["halt"]):
		_angesagt = String(h["halt"])
		_sagen("Nächster Halt: %s, Ankunft %s Uhr" % [halt_name(h["halt"]), uhr(h["an"])], 5.0)
	elif l["fest"]:
		_angesagt = ""


## Nächster Halt des Schiffs, auf dem der Spieler ist: {halt, an}
func naechster() -> Dictionary:
	if b.is_empty() or fahrt != null or b.has("eigen"):
		return {}
	var t := boats.tageszeit()
	var v := float(b.get("verzug", 0.0))
	if bool(b["jetzt"]["fest"]):
		var ab := boats.naechste_abfahrt(b, t - v)
		if ab == INF or b.has("rueck"):
			return {}
		var h := boats.naechster_halt(b, ab + 1.0)
		if not h.is_empty():
			h["ab"] = ab + v
		return h
	var h2 := boats.naechster_halt(b, t - v)
	if not h2.is_empty():
		h2["an"] = float(h2["an"]) + v
	return h2


# --- Am Ruder ---------------------------------------------------------------------------------------------------------

func _fuehrer_zeigen(an: bool) -> void:
	for q: Node in get_tree().get_nodes_in_group("schiffsfuehrer"):
		if (b["node"] as Node).is_ancestor_of(q):
			(q as Node3D).visible = an


func ruder_uebernehmen() -> void:
	var l: Dictionary = b["jetzt"]
	if fahrt == null:
		_dienst = bool(l.get("gaeste", l["dienst"]))
		_liegt = String(l.get("halt", "")) if l["fest"] else ""
		_liege_dir = Boats.AUF if cos(float(l["w"])) > 0.0 else Boats.AB
		_fahrt_neu(l)
	zustand = STEUER
	ort = _ruder_ort()
	_v = Vector2.ZERO
	w.speed = 0.0
	w._yaw = _gier()
	_fuehrer_zeigen(false)
	rig.walk_yaw = _gier()
	rig.walk_pitch = -0.06
	_gleit_start()
	_sagen("W S Maschinentelegraf · A D Ruder · Leertaste Dampfpfeife · C Ansicht · Wenden: Stopp und Ruder ganz legen", 9.0)


func _fahrt_neu(l: Dictionary) -> void:
	fahrt = DampferFahrt.new()
	fahrt.setup(boats, b, l)
	b.erase("rueck")
	b.erase("verzug")
	b.erase("takt")
	b["eigen"] = _fuehren
	_anlegen = {}


func telegraf(um: int) -> void:
	if not _anlegen.is_empty():
		_sagen("Das Schiff legt gerade an", 2.0)
		return
	if fahrt.telegraf(um):
		_spielen("telegraf", 0.8)
		if _liegt != "" and fahrt.stufe != DampferFahrt.STOPP:
			fahrt.ablegen(float(boats._liege[_liegt]["ufer"]), 1.0 if fahrt.stufe > DampferFahrt.STOPP else -1.0)
			_liegt = ""
			_spielen("pfeife_kurz", 0.7)
			_sagen("Leinen los", 2.5)


## Wird von boats.gd je Bild gerufen, solange das Schiff nicht nach Fahrplan fährt
func _fuehren(t: float, delta: float) -> Dictionary:
	if fahrt == null:
		return boats._daheim(b)
	if not _anlegen.is_empty():
		var l := boats._aus([_anlegen], t)
		if not l.is_empty():
			l["gaeste"] = _dienst
			l["dienst"] = true
			fahrt.s = l["s"]
			fahrt.n = l["n"]
			fahrt.p = boats.punkt(l["s"], l["n"])
			boats.hindernis = {}
			return l
		_anlegen = {}
		_liegt = _an_halt
		_sagen("Festgemacht: " + _steg_name(_liegt), 3.5)
	if _liegt != "":
		var m := boats._lage(b, _liegt, _liege_dir)
		fahrt.u = 0.0
		fahrt.v = 0.0
		fahrt.r = 0.0
		fahrt.rad = 0.0
		boats.hindernis = {}
		return {"s": m["s"], "n": m["n"], "w": boats._winkel(_liege_dir, m["ufer"]), "vs": 0.0, "vn": 0.0, "vw": 0.0, "fest": true, "dienst": true, "gaeste": _dienst, "halt": _liegt}
	fahrt.rechnen(delta, _lenken())
	boats.hindernis = {"b": b, "p": fahrt.p, "v": fahrt.grund, "bug": Vector2.from_angle(fahrt.phi), "lang": b["d"]["laenge"], "breit": b["d"]["breite"]}
	return fahrt.lage(_dienst)


var _liege_dir := Boats.AUF


func _lenken() -> float:
	if zustand != STEUER:
		return 0.0
	if not is_nan(test_ruder):
		return test_ruder
	return Input.get_axis("walk_left", "walk_right")


func _am_ruder() -> void:
	ort = _ruder_ort()
	_v = Vector2.ZERO
	w.speed = 0.0
	w._yaw = _gier()
	if fahrt.stoss > 0.12 and _stoss_t <= 0.0:
		_stoss_t = 2.5
		rig.shake = clampf(fahrt.stoss * 0.02, 0.004, 0.03)
		_spielen("stoss", clampf(fahrt.stoss * 0.7, 0.25, 1.0))
		Controls.vibrate(0.3, clampf(fahrt.stoss * 0.4, 0.1, 0.6), 0.25)
	if fahrt.stoss > 0.0 and fahrt.hinweis != "":
		main.hud.message(fahrt.hinweis, 1.5)
		meldung = fahrt.hinweis
	fahrt.stoss = 0.0


static func _steg_name(h: String) -> String:
	return "Terrassenufer, Brücke " + h if h.is_valid_int() else halt_name(h)


func _steg_suchen() -> Dictionary:
	## Freier Anleger in der Nähe, an dem das Schiff jetzt festmachen könnte. Mit „grund“, wenn noch etwas fehlt
	var bug := cos(float(b["jetzt"]["w"]))
	var dir := Boats.AUF if bug > 0.0 else Boats.AB
	var best := {}
	for h: String in boats._liege:
		if h == "7" and boats.carola:
			continue
		var m := boats._lage(b, h, dir)
		var ds := absf(float(m["s"]) - fahrt.s)
		var dn := absf(float(m["n"]) - fahrt.n)
		if ds > 75.0 or dn > 55.0 or (not best.is_empty() and ds + dn > float(best["weit"])) or not _steg_frei(m):
			continue
		best = {"halt": h, "lage": m, "dir": dir, "weit": ds + dn, "name": _steg_name(h)}
	if best.is_empty():
		return {}
	if fahrt.grund.length() > 1.6:
		best["grund"] = "%s: zum Anlegen langsamer fahren" % best["name"]
	elif absf(bug) < 0.80:
		best["grund"] = "%s: zum Anlegen parallel zum Ufer drehen" % best["name"]
	return best


func _steg_frei(m: Dictionary) -> bool:
	var lang := float(b["d"]["laenge"])
	for a: Dictionary in boats.boats:
		if a == b or not a.has("jetzt"):
			continue
		var l: Dictionary = a["jetzt"]
		if absf(float(l["s"]) - float(m["s"])) < (lang + float(a["d"]["laenge"])) * 0.5 + 1.0 and absf(float(l["n"]) - float(m["n"])) < 13.0:
			return false
		# auch wer gleich zurückkommt, braucht seinen Platz
		var q: Dictionary = a["heim"]
		if absf(float(q["s"]) - float(m["s"])) < (lang + float(a["d"]["laenge"])) * 0.5 - 6.0 and absf(float(q["n"]) - float(m["n"])) < 13.0:
			return false
	return true


func anlegen() -> void:
	if _anker.is_empty() or _anker.has("grund"):
		return
	var m: Dictionary = _anker["lage"]
	var l := fahrt.lage(_dienst)
	_liege_dir = _anker["dir"]
	_an_halt = _anker["halt"]
	var seite := 1 if float(l["w"]) <= 0.0 else -1
	var ziel := boats._winkel(_liege_dir, seite)
	_anlegen = boats.durch_punkte(l, boats.tageszeit(), [[lerpf(float(m["s"]), fahrt.s, 0.35), lerpf(float(m["n"]), fahrt.n, 0.42), ziel, 0.12 * signf(float(m["s"]) - fahrt.s)], [m["s"], m["n"], ziel, 0.0]])
	fahrt.stufe = DampferFahrt.STOPP
	fahrt.antwort = DampferFahrt.STOPP
	_spielen("telegraf", 0.8)
	_sagen("Der Schiffsführer legt an: " + String(_anker["name"]), 3.0)


func ruder_verlassen() -> void:
	zustand = DECK
	_such = 0.3
	aktion = {}
	_fuehrer_zeigen(true)
	# neben dem Schiffsführer stehen, hinter ihm verdeckt sein Rücken die Sicht nach vorn
	var r := deck.nahe(_ruder_ort() + Vector3(0.85, 0, 0.45), 2.5, 0.7)
	if r.is_finite():
		ort = r
	_gleit_start()
	if _liegt == "":
		heimschicken(b)
		fahrt = null
		_sagen("Der Schiffsführer übernimmt und fährt zurück zum Liegeplatz", 4.0)
	elif _nach_plan(b):
		# nie abgelegt: wieder dem Fahrplan übergeben, sonst bliebe das Schiff zur Abfahrtszeit liegen, solange der Spieler an Bord ist
		heimschicken(b)
		fahrt = null
		_liegt = ""


## Liegt das Schiff genau dort, wo es nach Fahrplan gerade liegen soll?
func _nach_plan(s: Dictionary) -> bool:
	var l: Dictionary = s["jetzt"]
	var plan := boats.lage(s, boats.tageszeit())
	return l["fest"] and plan["fest"] and String(plan["halt"]) == String(l.get("halt", "")) and absf(float(plan["s"]) - float(l["s"])) < 0.5 \
		and cos(float(plan["w"]) - float(l["w"])) > 0.9


## Schiff aus der Hand geben: Es fährt sichtbar an seinen Liegeplatz und folgt dann wieder dem Fahrplan
func heimschicken(s: Dictionary) -> void:
	var l: Dictionary = s["jetzt"]
	s.erase("eigen")
	boats.hindernis = {}
	if _nach_plan(s):
		return                                   # liegt schon dort, wo es hingehört
	boats.rueckweg(s, l, boats.tageszeit())


func _nachlauf(delta: float) -> void:
	## Verlassenes Schiff: erst ablegen, wenn der Spieler ein paar Schritte weg ist, spätestens nach hundert Sekunden
	if _verlassen.is_empty():
		return
	var s: Dictionary = _verlassen["b"]
	_verlassen["t"] = float(_verlassen["t"]) - delta
	if s["node"] == null:
		s.erase("eigen")
		_verlassen = {}
		return
	var t := float(_verlassen["t"])
	if t <= -60.0 or (t <= 0.0 and w.global_position.distance_to(_steg_welt(s)) > 6.0):
		_verlassen = {}
		_liegt = ""
		heimschicken(s)


func _steg_welt(s: Dictionary) -> Vector3:
	return (s["node"] as Node3D).global_transform * _steg_lokal(s)


# --- Kamera -----------------------------------------------------------------------------------------------------------

func _gleit_start() -> void:
	_gleit = 1.0
	_gleit_von = (b["node"] as Node3D).global_transform.affine_inverse() * rig.cam.global_transform
	_gleit_fov = rig.cam.fov


func _kamera_weiter() -> void:
	_gleit_start()
	if zustand == STEUER:
		blick_ruder = (blick_ruder + 1) % BLICK_RUDER.size()
		main.hud.message(BLICK_RUDER[blick_ruder], 1.2)
		if blick_ruder != 2:
			rig.walk_yaw = _gier()
			rig.walk_pitch = -0.06 if blick_ruder != 1 else -0.16
	else:
		blick = ((blick + 1) % BLICK_DECK.size()) as Blick
		main.hud.message(BLICK_DECK[blick], 1.2)


func _kamera(delta: float) -> void:
	var lx := Input.get_axis("look_left", "look_right")
	var ly := Input.get_axis("look_down", "look_up")
	rig.walk_yaw = wrapf(rig.walk_yaw - lx * absf(lx) * 3.0 * delta, -PI, PI)
	rig.walk_pitch = clampf(rig.walk_pitch + ly * absf(ly) * 2.0 * delta, -1.3, 1.2)
	w.cam_yaw = rig.walk_yaw
	var n: Node3D = b["node"]
	var gier := rig.walk_yaw + (PI if Input.is_action_pressed("look_back") else 0.0)
	var rot := Basis(Vector3.UP, gier) * Basis(Vector3.RIGHT, rig.walk_pitch)
	# Wer an Bord steht, neigt sich mit dem Schiff: Es bleibt ruhig und der Horizont kippt leicht
	var neigung := n.global_basis.orthonormalized() * Basis(Vector3.UP, _gier()).inverse()
	var auge := w.global_position + n.global_basis.y * 1.63
	var cam := rig.cam
	var bild := 60.0
	var aussen := (zustand == STEUER and blick_ruder == 2) or (zustand != STEUER and blick == Blick.AUSSEN)
	var ich := (zustand == STEUER and (blick_ruder == 0 or blick_ruder == 3)) or (zustand != STEUER and blick == Blick.ICH)
	var ziel := auge
	var d: Dictionary = b["d"]
	if aussen:
		# Kreis um das Schiff; nie unter Wasser, nie in Brücken oder Ufern
		var lang := float(d["laenge"])
		var mitte := n.global_position + Vector3(0.0, 4.0, 0.0)
		var ab := Vector3(rot.z.x, clampf(rot.z.y + 0.12, 0.02, 0.95), rot.z.z).normalized() * (lang * 0.62 + 16.0)
		var frei := _welt_frei(mitte, ab)
		_cam_d = minf(frei, lerpf(_cam_d, frei, 1.0 - exp(-2.5 * delta))) if _cam_d <= 1.0 else frei
		ziel = mitte + ab * maxf(_cam_d, 0.25)
		ziel.y = maxf(ziel.y, boats.water_y(ziel.x, ziel.z) + 1.6)
		rot = Basis.looking_at(mitte - ziel, Vector3.UP)
		bild = 55.0
	elif zustand == STEUER and blick_ruder == 1:
		# über dem Ruderhaus und vor dem Schornstein, sonst steht er mitten im Bild
		var schlot := n.get_node_or_null("Schornstein") as Node3D
		var platz := clampf(schlot.position.z - ort.z - 1.4, 1.5, 7.0) if schlot and schlot.position.z > ort.z else 7.0
		var fuss := n.global_transform * (_ruder_ort() + Vector3(-ort.x, 4.4, 0.4))
		var ab2 := rot.z * platz + Vector3(0.0, 0.5, 0.0)
		ziel = fuss + ab2 * _welt_frei(fuss, ab2)
		bild = 58.0
	elif zustand == STEUER and blick_ruder == 3:
		var bug := Vector3(0.7, 0.0, -float(d["laenge"]) * 0.5 + 4.6)      # neben der Fahne
		var h := deck.nahe(Vector3(0.0, 1.8, bug.z), 4.0, 1.5)
		bug.y = (h.y if h.is_finite() else 1.8) + 1.7
		ziel = n.global_transform * bug
		rot = neigung * rot
	elif ich:
		rot = neigung * rot
		if zustand == STEUER:
			ziel += -n.global_basis.z * 0.12
	else:
		# hinter der Schulter; Wände und Decks des Schiffs halten die Kamera im selben Raum
		var weit := 2.9 if blick == Blick.NAH else 5.4
		# Je dichter die Kamera herankommt, desto weiter schaut sie an der Schulter vorbei, sonst füllt der Kopf das Bild
		var seite := auge + Vector3(0, 0.12, 0) + rot.x * lerpf(0.62, 0.3, clampf((_cam_d - 1.4) / 1.6, 0.0, 1.0))
		var inv := n.global_transform.affine_inverse()
		seite = auge + (seite - auge) * deck.sicht(inv * auge, inv * seite)
		var ab3 := rot.z * weit
		var frei3 := 1.0
		for o: Vector3 in [Vector3.ZERO, rot.x * 0.16, rot.x * -0.16, rot.y * 0.13, rot.y * -0.13]:
			frei3 = minf(frei3, deck.sicht(inv * (seite + o), inv * (seite + o + ab3)))
		frei3 = minf(frei3, _welt_frei(seite, ab3)) * weit
		_cam_d = minf(frei3, lerpf(_cam_d, frei3, 1.0 - exp(-5.0 * delta)))
		ziel = _im_raum(seite + rot.z * maxf(_cam_d, 0.12))
		# Bleibt hinter der Figur zu wenig Platz (Maschinenraum, Niedergang, vor einer Wand), ist die Augensicht die bessere. Erst nach einem
		# Augenblick und mit Abstand zwischen den Schwellen, damit sie beim Umsehen nicht hin und her springt
		var platz := auge.distance_to(_im_raum(seite + rot.z * maxf(frei3, 0.12)))
		_eng_t = _eng_t + delta if (platz > 2.2 if _eng else platz < 1.55) else 0.0
		if _eng_t > (0.6 if _eng else 0.2):
			_eng = not _eng
			_eng_t = 0.0
			_gleit_start()
		ich = _eng or _cam_d < 0.7
		if _eng:
			rot = neigung * rot
			ziel = auge
	w.set_ghost(ich)
	cam.global_transform = Transform3D(rot, ziel)
	_wackel += delta
	rig.shake = maxf(rig.shake - delta * 0.03, 0.0)
	if rig.shake > 0.001:
		cam.rotate_object_local(Vector3.RIGHT, sin(_wackel * 11.0) * rig.shake * 0.7)
		cam.rotate_object_local(Vector3.BACK, sin(_wackel * 8.3) * rig.shake * 0.5)
	cam.near = 0.05 if not aussen else 0.1
	cam.fov = bild
	if _gleit > 0.0:
		_gleit = maxf(_gleit - delta / 0.7, 0.0)
		var k := smoothstep(0.0, 1.0, _gleit)
		cam.global_transform = cam.global_transform.interpolate_with(n.global_transform * _gleit_von, k)
		cam.fov = lerpf(bild, _gleit_fov, k)


var _wackel := 0.0
var _eng := false                # zu eng für die Kamera hinter der Figur
var _eng_t := 0.0


## Im Maschinenraum unter der eingezogenen Decke und zwischen den Wänden bleiben
func _im_raum(z: Vector3) -> Vector3:
	if not is_instance_valid(_maschine) or absf(ort.z - _maschine.position.z) >= _maschine.raum.z or ort.y >= _maschine.raum.y - 1.2:
		return z
	var n: Node3D = b["node"]
	var innen := n.global_transform.affine_inverse() * z
	innen.x = clampf(innen.x, -_maschine.raum.x, _maschine.raum.x)
	innen.y = minf(innen.y, _maschine.raum.y)
	return n.global_transform * innen


## Freier Anteil des Wegs in der Welt (Brücken, Kaimauern, Gebäude); das eigene Schiff hat an Bord keine Kästen
func _welt_frei(von: Vector3, um: Vector3) -> float:
	if _ball == null:
		_ball = SphereShape3D.new()
		_ball.radius = 0.2
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _ball
	q.collision_mask = 1
	q.transform = Transform3D(Basis(), von)
	q.motion = um
	return rig.get_world_3d().direct_space_state.cast_motion(q)[0]


# --- Klang und Dampfpfeife --------------------------------------------------------------------------------------------

func _strom_laden(name_: String, schleife: bool) -> AudioStream:
	var p := KLANG + name_ + ".wav"
	if not ResourceLoader.exists(p):
		return null
	var s: AudioStream = load(p)
	if schleife and s is AudioStreamWAV:
		var v := s as AudioStreamWAV
		v.loop_mode = AudioStreamWAV.LOOP_FORWARD
		v.loop_begin = 0
		v.loop_end = int(v.get_length() * v.mix_rate)
	return s


func _sprecher(eltern: Node, name_: String, p: Vector3, schleife: bool, weite: float) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new()
	a.stream = _strom_laden(name_, schleife)
	a.unit_size = weite
	a.max_distance = weite * 60.0
	a.position = p
	a.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	eltern.add_child(a)
	return a


func _klang_an() -> void:
	var d: Dictionary = b["d"]
	var n: Node3D = b["node"]
	var h := float(d["laenge"]) * 0.5
	var r := SteamerModel.ort(d, d["fuehrer"])
	if d["rad"] != null:
		var z := float(d["rad"][0]) - h
		for seite: float in [-1.0, 1.0]:
			_klang["rad%d" % int(seite)] = _sprecher(n, "rad_schleife", Vector3(seite * float(d["breite"]) * 0.42, 1.0, z), true, 7.0)
		_klang["maschine"] = _sprecher(n, "maschine_schleife", Vector3(0.0, 1.6, z), true, 3.0)
	else:
		_klang["maschine"] = _sprecher(n, "diesel_schleife", Vector3(0.0, 1.0, h * 0.6), true, 5.0)
	_klang["wasser"] = _sprecher(n, "wasser_schleife", Vector3(0.0, 0.5, -h + 6.0), true, 6.0)
	_klang["pfeife"] = _sprecher(n, "pfeife", _pfeife_ort(), false, 40.0)
	_klang["pfeife_kurz"] = _sprecher(n, "pfeife_kurz", _pfeife_ort(), false, 40.0)
	_klang["telegraf"] = _sprecher(n, "telegraf", r + Vector3(0.0, 1.2, -0.5), false, 5.0)
	_klang["stoss"] = _sprecher(n, "stoss", Vector3(0.0, 0.5, -h * 0.5), false, 14.0)


func _pfeife_ort() -> Vector3:
	var n: Node3D = b["node"]
	var s := n.find_child("Schornstein", true, false) as Node3D
	if s:
		return s.position + Vector3(0.0, 2.2, -0.5)
	return SteamerModel.ort(b["d"], b["d"]["fuehrer"]) + Vector3(0.0, 3.0, 0.5)


func _klang_schritt(delta: float) -> void:
	_stoss_t = maxf(_stoss_t - delta, 0.0)
	var l: Dictionary = b["jetzt"]
	var fest: bool = l["fest"]
	var durch := absf(float(l.get("wasser", float(l["vs"]) + Boats.STROM * cos(float(l["w"]))))) if not fest else 0.0
	var om := absf(float(l.get("rad", durch * 1.25))) / maxf(float(b["d"]["radius"]) * 0.82, 0.8) if not fest else 0.0
	for k: String in ["rad-1", "rad1", "maschine", "wasser"]:
		if not _klang.has(k):
			continue
		var a: AudioStreamPlayer3D = _klang[k]
		var v := 0.0
		if k == "wasser":
			v = clampf(durch / 4.0, 0.0, 1.0) * 0.7
			a.pitch_scale = 0.8 + clampf(durch * 0.08, 0.0, 0.5)
		elif k == "maschine":
			v = 0.35 + 0.45 * clampf(om / 3.0, 0.0, 1.0) if om > 0.1 else (0.12 if b["d"]["rad"] != null else 0.3)
			a.pitch_scale = clampf(om / 2.4, 0.3, 2.0) if b["d"]["rad"] != null else 0.8 + clampf(durch * 0.12, 0.0, 0.7)
		else:
			v = clampf(om / 2.4, 0.0, 1.0)
			a.pitch_scale = clampf(om / 2.4, 0.3, 2.0)
		if a.stream == null:
			continue
		if v < 0.01:
			if a.playing:
				a.stop()
			continue
		a.volume_db = linear_to_db(v)
		if not a.playing:
			a.play(randf() * 1.5)
	_pfiff_t -= delta
	if _pfiff and is_instance_valid(_pfiff):
		_pfiff.emitting = _pfiff_t > 0.0


func _spielen(k: String, laut: float) -> void:
	if not _klang.has(k):
		return
	var a: AudioStreamPlayer3D = _klang[k]
	if a.stream:
		a.volume_db = linear_to_db(laut)
		a.play()


func pfeife() -> void:
	if _pfiff_t > -0.4:
		return
	_spielen("pfeife", 1.0)
	_pfiff_t = 1.7
	if b["d"]["rad"] == null:
		return                       # die Salonschiffe haben Motoren und ein Horn, dort steigt kein Dampf auf
	if _pfiff == null or not is_instance_valid(_pfiff):
		_pfiff = Boats._teilchen(90, 1.8, 0.7, Color(0.92, 0.93, 0.94))
		_pfiff.visibility_aabb = AABB(Vector3(-15, -5, -15), Vector3(30, 25, 30))
		var pm := ParticleProcessMaterial.new()
		pm.direction = Vector3(0, 1, 0.25)
		pm.spread = 9.0
		pm.initial_velocity_min = 5.0
		pm.initial_velocity_max = 8.0
		pm.damping_min = 3.0
		pm.damping_max = 4.5
		pm.gravity = Vector3(0, 0.6, 0)
		pm.scale_min = 0.5
		pm.scale_max = 1.1
		pm.scale_curve = Boats._verlauf([Vector2(0, 0.4), Vector2(0.3, 1.6), Vector2(1, 3.6)])
		pm.color_ramp = Boats._blende(0.5)
		_pfiff.process_material = WERKSTOFF_VORRAT.teilchen("Pfeifendampf", pm)
		_pfiff.position = _pfeife_ort()
		(b["node"] as Node3D).add_child(_pfiff)
		_klang["pfiff"] = _pfiff
	_pfiff.emitting = true


func _abfahrtspfiff() -> void:
	## Ablegen kündigt jedes Schiff in Hörweite mit der Pfeife an
	for s: Dictionary in boats.boats:
		if s["node"] == null or not s.has("jetzt"):
			continue
		var fest: bool = s["jetzt"]["fest"]
		var war: bool = s.get("war_fest", fest)
		s["war_fest"] = fest
		if war and not fest and not s.has("eigen") and (s["node"] as Node3D).global_position.distance_to(rig.cam.global_position) < 450.0:
			var a := _sprecher(s["node"], "pfeife", Vector3(0, 7, 0), false, 40.0)
			if a.stream == null or AudioServer.is_bus_mute(0):
				a.queue_free()
				continue
			a.finished.connect(a.queue_free)
			a.play()
