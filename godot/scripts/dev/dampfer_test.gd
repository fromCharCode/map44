class_name DampferTest
extends Node
## Entwickler: Prüflauf an Bord der Weißen Flotte mit der echten Figur, den echten Tastenwegen und der echten Fahrdynamik.
##   godot --path . -- --drive=x,z --dampfertest=<json>
## Datei: Liste von Schritten, der Reihe nach abgearbeitet:
##   ["uhr", h]  ["tempo", n]  Engine.time_scale        ["ort", x, z, Name]  Wagen versetzen      ["raus"] aussteigen
##   ["gang", Schiff, Halt]    vom Land über den Landgang zum Schiff laufen, mit Physik
##   ["taste"]                 Eingabetaste, prüft den angebotenen Text        ["warte", s]
##   ["lauf", Ziel, max_s]     an Deck gehen: ruder, einstieg, bug, heck, oben      ["irr", s]  ziellos laufen, prüft jeden Schritt
##   ["fahrt", max_s, Raffer]  bis zum nächsten Halt mitfahren        ["steuer", km_s, max_s]  zum Flusskilometer s lenken
##   ["anlegen", Halt, max_s]  ansteuern und festmachen               ["heim", Schiff, max_s]  Rückweg überwachen
##   ["wenden", max_s, eng]  Stopp, Ruder ganz legen (eng = zum nahen Ufer hin, der ungünstige Fall), bis der Bug in die Gegenrichtung zeigt
##   ["sperre", s, dauer]  auf eine zu niedrige Brücke bei s zufahren, das Schiff muss davor stehen bleiben
##   ["ramm", ds, n, s]  mit voller Kraft auf den Punkt ds Meter voraus, n quer halten, s Sekunden lang; danach zurücksetzen und freikommen
##   ["begegnung", Schiff, max_s]  Maschine stoppen, treiben lassen und zusehen, ob das andere Schiff wartet oder vorbeikommt
##   ["wetter", Nr, s]  Wetter setzen und warten      ["hilfe"]  Hilfe auf oder zu
##   ["blick", Art, gier°, nick°]  Kamera, gier gegen den Bug          ["bild", Pfad]
##   ["mess", Name]            Bildrate und Rechenzeit über 4 s
##   ["kosten", Name]          Skriptzeit der eigenen Knoten        ["betreten", Schiff]  einmaliger Aufwand beim Betreten
##   ["tief"]                  größte Eindringtiefe des Rumpfs seit der letzten Abfrage
##   ["pfeiler"]               Durchfahrten der Brücken gegen die Kollision im Spiel messen
## Jede Prüfung schreibt OK oder FEHLER, am Ende steht die Zahl der Fehler.

var main: Node
var d: Dampfer
var steps: Array = []
var fehler := 0
var _zeit := 0.0
var _sprung := 0.0
var _alt := {}


func start(m: Node, args: Dictionary) -> void:
	main = m
	steps = JSON.parse_string(FileAccess.get_file_as_string(String(args["dampfertest"])))
	_run()


func _sag(t: String) -> void:
	print("DAMPFER ", t, "   [%.0f s]" % (Time.get_ticks_msec() / 1000.0))


func _pruef(ok: bool, t: String) -> void:
	if not ok:
		fehler += 1
	_sag(("OK      " if ok else "FEHLER  ") + t)


func _process(delta: float) -> void:
	_zeit += delta
	if d == null:
		return
	# Kein Schiff in Sicht darf springen: Weg je Bild gegen die mögliche Fahrt. Die Uhr läuft den Schiffen je nach Reihenfolge der Knoten
	# ein Bild voraus, darum zählt nach einem Ruckler die längste der letzten Bildzeiten
	_dauer = maxf(delta, _dauer_alt)
	_dauer_alt = delta
	for b: Dictionary in main.boats.boats:
		if b["node"] == null:
			_alt.erase(b["key"])
			_alt_da.erase(b["key"])
			continue
		var p: Vector3 = (b["node"] as Node3D).global_position
		if _alt.has(b["key"]):
			var weg := p.distance_to(_alt[b["key"]])
			var erlaubt := 7.0 * _dauer * maxf(_raffer, 1.0) + 0.05
			if weg > maxf(erlaubt, _sprung) and p.distance_to(main.cam_rig.cam.global_position) < 1500.0:
				_sprung = weg
				_wer = "%s um %s, Bildzeit %.3f s" % [b["key"], Dampfer.uhr(main.boats.tageszeit()), delta]
		_alt[b["key"]] = p
		var g := (b["node"] as Node3D).global_basis.get_euler().y
		if _gier.has(b["key"]) and _alt_da.has(b["key"]) and p.distance_to(main.cam_rig.cam.global_position) < 1500.0:
			var dg := absf(angle_difference(_gier[b["key"]], g))
			if dg > 0.05 * _dauer * maxf(_raffer, 1.0) + 0.004 and dg > _drehsprung:
				_drehsprung = dg
				_wer += ", Drehung %s um %s" % [b["key"], Dampfer.uhr(main.boats.tageszeit())]
		_gier[b["key"]] = g
		_alt_da[b["key"]] = true


var _raffer := 1.0
var _dauer := 0.0
var _dauer_alt := 0.0
var _wer := "keins"
var _gier := {}
var _alt_da := {}
var _drehsprung := 0.0


func _warte(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _schiff(k: String) -> Dictionary:
	for b: Dictionary in main.boats.boats:
		if String(b["key"]) == k:
			return b
	return {}


func _run() -> void:
	while not main.ready_to_play or main.walker == null or not main.world.has_ground(main.player.global_position.x, main.player.global_position.z):
		await get_tree().process_frame
	await _warte(1.0)
	d = main.dampfer
	var w: Walker = main.walker
	for st: Array in steps:
		match String(st[0]):
			"uhr":
				main.env_mgr.set_time(float(st[1]))
				_alt = {}
				await _warte(0.5)
				_alt = {}
				_alt_da = {}
				_sprung = 0.0
				_drehsprung = 0.0
			"tempo":
				Engine.time_scale = float(st[1])
			"ort":
				await main._teleport_to(float(st[1]), float(st[2]), String(st[3]))
				await _warte(2.0)
				_pruef(d.zustand == Dampfer.LAND and not main.on_foot() and main.cam_rig.is_processing(), "ort %s: Wagen bei %s" % [st[3], str(main.player.global_position.snapped(Vector3.ONE))])
			"raus":
				main._leave_car()
				await _warte(1.0)
				_pruef(main.on_foot(), "ausgestiegen bei %s" % str(w.global_position.snapped(Vector3.ONE * 0.1)))
			"gang":
				await _gang(w, String(st[1]), String(st[2]))
			"taste":
				var t: String = String(d._angebot.get("text", "")) if d.zustand == Dampfer.LAND else String(d.aktion.get("text", ""))
				var vor := d.zustand
				if d.zustand == Dampfer.LAND and d._erlebnisse:
					# mit der gemeinsamen Liste der Angebote: dort starten, wie es die Taste täte
					var h: Array = d._erlebnisse.get("_nah")
					t = String(h[1]) if not h.is_empty() else ""
					if t != "":
						d._erlebnisse.call("starten", main, h[0])
				else:
					d.taste_test = true
				await _warte(0.3)
				while d.zustand == Dampfer.GANG:
					await get_tree().process_frame
				await _warte(0.4)
				_pruef(t != "" and d.zustand != vor or t.begins_with("Anlegen") or t.begins_with("hin"), "Taste „%s“: Zustand %d -> %d, Meldung „%s“" % [t, vor, d.zustand, d.meldung])
			"warte":
				await _warte(float(st[1]))
			"lauf":
				await _lauf(w, String(st[1]), float(st[2]))
			"irr":
				await _irr(w, float(st[1]))
			"fahrt":
				await _fahrt(float(st[1]), float(st[2]))
			"steuer":
				await _steuer(float(st[1]), float(st[2]))
			"anlegen":
				await _anlegen(String(st[1]), float(st[2]))
			"wenden":
				await _wenden(float(st[1]), bool(st[2]))
			"sperre":
				await _sperre(float(st[1]), float(st[2]))
			"ramm":
				await _ramm(float(st[1]), float(st[2]), float(st[3]))
			"begegnung":
				await _begegnung(String(st[1]), float(st[2]))
			"heim":
				await _heim(String(st[1]), float(st[2]))
			"pfeife":
				d.pfeife()
			"wetter":
				main.env_mgr.set_weather(int(st[1]))
				await _warte(float(st[2]))
			"hilfe":
				main.help_overlay.toggle()
				await _warte(0.5)
			"blick":
				if d.zustand == Dampfer.STEUER:
					d.blick_ruder = int(st[1])
				else:
					d.blick = int(st[1]) as Dampfer.Blick
					main.cam_rig.walk_mode = mini(int(st[1]), 2)
				d._gleit = 0.0
				var g: float = d._gier() if d.aktiv() else 0.0
				main.cam_rig.walk_yaw = wrapf(g + deg_to_rad(float(st[2])), -PI, PI)
				main.cam_rig.walk_pitch = deg_to_rad(float(st[3]))
				await _warte(1.2)
			"bild":
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_jpg(String(st[1]), 0.9)
				_sag("Bild %s, %d FPS" % [String(st[1]).get_file(), Engine.get_frames_per_second()])
			"mess":
				await _warte(1.5)
				var bilder := 0
				var laengste := 0.0
				var skript := 0.0
				var t0 := Time.get_ticks_usec()
				while Time.get_ticks_usec() - t0 < 4000000:
					var a := Time.get_ticks_usec()
					await get_tree().process_frame
					laengste = maxf(laengste, (Time.get_ticks_usec() - a) / 1000.0)
					skript += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
					bilder += 1
				for q: Dictionary in main.boats.boats:
					var nah: Node = (q["gaeste"] as Node).get_node_or_null("Gäste_nah") if q["node"] != null else null
					if nah and nah.get_child_count() > 0:
						_sag("GÄSTE %s: %d gute Figuren nahe der Kamera" % [q["key"], nah.get_child_count()])
				_sag("MESS %s: %.1f FPS, längstes Bild %.1f ms, Rechenzeit je Bild %.2f ms, Zeichenaufrufe %d, Dreiecke %.2f Mio." % [st[1], bilder * 1e6 / (Time.get_ticks_usec() - t0), laengste, skript / bilder,
					Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
			"tief":
				if d.fahrt:
					_pruef(d.fahrt.tiefste < 0.6, "tiefste Eindringung seit der Übernahme %.2f m (%s)" % [d.fahrt.tiefste, d.fahrt.tiefste_wo])
					d.fahrt.tiefste = 0.0
			"kosten":
				# reine Skriptzeit der eigenen Knoten, Mittel aus 60 Aufrufen; an Land ohne Schiff
				var t1 := Time.get_ticks_usec()
				for i in 60:
					d._process(0.0)
				var t2 := Time.get_ticks_usec()
				if d.fahrt:
					for i in 60:
						d.fahrt.rechnen(1.0 / 60.0, 0.0)
				var t3 := Time.get_ticks_usec()
				_sag("KOSTEN %s: Bordteil %.3f ms, Fahrdynamik %.3f ms je Bild" % [st[1], (t2 - t1) / 60000.0, (t3 - t2) / 60000.0])
			"betreten":
				# was beim ersten Schritt an Bord einmalig geladen wird
				var bs := _schiff(String(st[1]))
				var t4 := Time.get_ticks_usec()
				var dk := DampferDeck.fuer(String(st[1]))
				var t5 := Time.get_ticks_usec()
				if bs["node"] != null:
					dk.koerper_aus(bs["node"])
				_sag("BETRETEN %s: Deckskarte %.1f ms, Kameranetz %.1f ms (Schiff geladen: %s)" % [st[1], (t5 - t4) / 1000.0, (Time.get_ticks_usec() - t5) / 1000.0, bs["node"] != null])
			"pfeiler":
				await _pfeiler()
	_pruef(_sprung < 0.5 and _drehsprung < 0.05, "größter Sprung eines Schiffs in Sicht %.2f m, größter Drehsprung %.1f Grad (%s)" % [_sprung, rad_to_deg(_drehsprung), _wer])
	_sag("ENDE, %d Fehler" % fehler)
	get_tree().quit(1 if fehler > 0 else 0)


func _gang(w: Walker, k: String, halt: String) -> void:
	var b := _schiff(k)
	var l: Dictionary = main.boats._liege[halt]
	if d.zustand != Dampfer.LAND:
		_pruef(false, "gang: noch an Bord")
		return
	w.global_position = Vector3(l["steg"][0], 100.0, l["steg"][1])      # die Kacheln am neuen Ort laden
	w.set_physics_process(false)
	for i in 600:
		await get_tree().process_frame
		if main.world.has_ground(l["steg"][0], l["steg"][1]) and main.world.all_loaded() and b["node"] != null:
			break
	await _warte(1.0)
	var a := Vector2(l["steg"][0], l["steg"][1])
	var e := Vector2(l["steg"][2], l["steg"][3])
	var r := (e - a).normalized()
	var pt: Transform3D = main.boats.ponton(halt)
	var c := Vector2(pt.origin.x, pt.origin.z)
	var ziele: Array = [a - r * 1.5, a.lerp(e, 0.5), e]
	var steg: Vector3 = d._steg_ort(b)
	ziele.append(Vector2(steg.x, steg.z))
	var s: Vector2 = a - r * 4.0
	var y: float = main.world.ground_height(s.x, s.y) if main.world.has_method("ground_height") else 200.0
	var q := PhysicsRayQueryParameters3D.create(Vector3(s.x, y + 30.0, s.y), Vector3(s.x, y - 300.0, s.y), 1)
	var hit: Dictionary = {}
	for i in 100:                                          # der Boden zum Begehen kommt einige Bilder nach der Kachel
		hit = main.get_world_3d().direct_space_state.intersect_ray(q)
		if not hit.is_empty():
			break
		await _warte(0.1)
	if hit.is_empty():
		w.set_physics_process(true)
		_pruef(false, "gang: kein Boden am Land vor %s" % halt)
		return
	w.start((hit["position"] as Vector3) + Vector3(0, 0.05, 0), 0.0)
	await _warte(0.4)
	var t0 := _zeit
	w.override_input = true
	for z: Vector2 in ziele:
		while _zeit - t0 < 90.0:
			var v := z - Vector2(w.global_position.x, w.global_position.z)
			if v.length() < 0.5:
				break
			w.test_dir = v.normalized()
			await get_tree().physics_frame
	w.test_dir = Vector2.ZERO
	w.override_input = false
	await _warte(0.4)
	var nah: Array = d._erlebnisse.get("_nah") if d._erlebnisse else []
	_pruef(d._angebot.has("text") or not nah.is_empty(), "über den Landgang bis %.1f m vor den Eingang (Ponton %.1f m), Höhe über dem Wasser %.2f m, Angebot „%s“" % [Vector2(steg.x, steg.z).distance_to(Vector2(w.global_position.x, w.global_position.z)),
		c.distance_to(Vector2(w.global_position.x, w.global_position.z)), w.global_position.y - main.boats.water_y(w.global_position.x, w.global_position.z), d._angebot.get("text", "")])


## An Deck zum Ziel: über die Tore wie ein Spieler, immer durch die gewöhnliche Bewegung (Walker._wish)
func _lauf(w: Walker, wohin: String, max_s: float) -> void:
	if d.zustand != Dampfer.DECK:
		_pruef(false, "Deckgang %s: nicht an Deck" % wohin)
		return
	var dk := d.deck
	var h := float(d.b["d"]["laenge"]) * 0.5
	var ziel := Vector3.ZERO
	match wohin:
		"ruder": ziel = dk.nahe(d._ruder_ort(), 2.5, 0.7)
		"einstieg": ziel = d._eingang(d._steg_lokal(d.b))
		"bug": ziel = dk.nahe(Vector3(0, 1.8, -h + 7.0), 6.0, 1.0)
		"heck": ziel = dk.nahe(Vector3(0, 1.8, h - 7.0), 6.0, 1.0)
		"maschine": ziel = dk.nahe(Vector3(1.7, 1.5, float(d.b["d"]["rad"][0]) - h + 0.6), 3.0, 0.8)
		"oben": ziel = dk.nahe(Vector3(0, float(d.b["d"]["fuehrer"][2]), 6.0), 6.0, 0.6)
		"theke": ziel = dk.nahe(Vector3(1.6, float(d.b["d"]["fuehrer"][2]), 44.2 - h), 2.0, 0.6)          # Ausschank auf Dresden und Leipzig
	var t0 := _zeit
	var tore: Array = dk.weg(dk.deck(d.ort), dk.deck(ziel))
	var strecke := 0.0
	w.override_input = true
	for i in tore.size() + 1:
		var z: Vector3 = tore[i][0] if i < tore.size() else ziel
		var pf := dk.pfad(d.ort, z)
		if pf.is_empty():
			break
		var j := 0
		while _zeit - t0 < max_s:
			while j < pf.size() - 1 and Vector2(pf[j].x - d.ort.x, pf[j].z - d.ort.z).length() < 0.16:
				j += 1
			var v := Vector2(pf[j].x - d.ort.x, pf[j].z - d.ort.z)
			if i < tore.size() and Vector2(z.x - d.ort.x, z.z - d.ort.z).length() < 0.4:
				var hin := Vector2(tore[i][1].x - z.x, tore[i][1].z - z.z)
				v = hin if hin.length() > 0.2 else v
				if String(tore[i][2]) == "bruecke":
					w.test_dir = Vector2.ZERO
					await _warte(0.3)
					d.taste_test = true
					await _warte(0.8)
					break
			elif i == tore.size() and v.length() < 0.3 and j == pf.size() - 1:
				break
			var g: Vector3 = (d.b["node"] as Node3D).global_basis * Vector3(v.x, 0, v.y).normalized()
			w.test_dir = Vector2(g.x, g.z)
			var alt := d.ort
			await get_tree().process_frame
			strecke += minf(alt.distance_to(d.ort), 1.0)
			if not d._tor.is_empty():
				while not d._tor.is_empty():
					await get_tree().process_frame
				break
	w.test_dir = Vector2.ZERO
	w.override_input = false
	await _warte(0.4)
	_pruef(d.ort.distance_to(ziel) < 1.0, "Deckgang %s: %.0f m über %d Übergänge in %.0f s, am Ende %.2f m vom Ziel, Deck %d, Ort %s" % [wohin, strecke, tore.size(), _zeit - t0, d.ort.distance_to(ziel), dk.deck(d.ort), str(d.ort.snapped(Vector3.ONE * 0.1))])


## Ziellos gegen alles laufen: Die Figur muss in jedem Bild auf einem Deck stehen
func _irr(w: Walker, s: float) -> void:
	if d.zustand != Dampfer.DECK:
		_pruef(false, "ziellos: nicht an Deck")
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var t0 := _zeit
	var ab := 0
	var bilder := 0
	var hoehen := {}
	var weg := 0.0
	var wechsel := 0.0
	w.override_input = true
	w.test_run = true
	while _zeit - t0 < s:
		if _zeit > wechsel:
			wechsel = _zeit + rng.randf_range(0.6, 3.0)
			w.test_dir = Vector2.from_angle(rng.randf() * TAU)
		var alt := d.ort
		await get_tree().process_frame
		bilder += 1
		weg += minf(alt.distance_to(d.ort), 1.0)
		if d._tor.is_empty() and d.deck.deck(d.ort) == 0:
			ab += 1
		hoehen[d.deck.deck(d.ort)] = true
		var q: Vector3 = (d.b["node"] as Node3D).global_transform.affine_inverse() * w.global_position
		if Vector2(q.x - d.ort.x, q.z - d.ort.z).length() > 0.02 or absf(q.y - d.ort.y) > 1.0:
			ab += 1
	w.test_dir = Vector2.ZERO
	w.test_run = false
	w.override_input = false
	_pruef(ab == 0 and weg > 5.0, "ziellos %.0f m in %d Bildern, %d Decks besucht, %d Bilder ohne Deck unter den Füßen" % [weg, bilder, hoehen.size(), ab])


func _fahrt(max_s: float, raffer: float) -> void:
	if d.zustand != Dampfer.DECK:
		_pruef(false, "Mitfahrt: nicht an Deck")
		return
	var b := d.b
	var von := String(b["jetzt"].get("halt", "?"))
	var h := d.naechster()
	var t0 := _zeit
	var s0 := float(b["jetzt"]["s"])
	var los := false
	var p0: Vector3 = d.ort
	_raffer = raffer
	while _zeit - t0 < max_s:
		main.env_mgr.set_time(main.env_mgr.hours + get_process_delta_time() * raffer / 3600.0)
		await get_tree().process_frame
		if not b["jetzt"]["fest"]:
			los = true
		elif los:
			break
		if d.zustand == Dampfer.LAND:
			break
	_raffer = 1.0
	_pruef(los and bool(b["jetzt"]["fest"]) and String(b["jetzt"].get("halt", "")) == String(h.get("halt", "-")), "mitgefahren von %s nach %s (Plan %s, an %s, wirklich %s), %.1f km, Figur an Deck %.2f m verschoben" % [von, b["jetzt"].get("halt", "?"),
		h.get("halt", "-"), Dampfer.uhr(float(h.get("an", 0.0))), Dampfer.uhr(main.boats.tageszeit()), absf(float(b["jetzt"]["s"]) - s0) / 1000.0, p0.distance_to(d.ort)])


## Lenkt wie ein Mensch: auf die Mitte der nächsten Durchfahrt oder die Kurslinie zu
func _steuer(ziel_s: float, max_s: float) -> void:
	if d.zustand != Dampfer.STEUER:
		_pruef(false, "nicht am Ruder")
		return
	var f := d.fahrt
	var t0 := _zeit
	var s0 := f.s
	var dir := 1.0 if ziel_s > f.s else -1.0
	var bruecken: Array = []
	var stoesse := 0
	var vmax := 0.0
	var alt := f.s
	var klapp := 0.0
	while f.stufe < 6:
		d.telegraf(1)
	while _zeit - t0 < max_s and (ziel_s - f.s) * dir > 0.0:
		_lenke_zu(f, f.s + dir * 95.0, dir)
		await get_tree().process_frame
		vmax = maxf(vmax, f.grund.length())
		klapp = maxf(klapp, main.boats.klapp(d.b, f.s) if not d.b["d"]["rad"] == null else 0.0)
		if f.hinweis != "" and _zeit - _stoss_t > 5.0:
			stoesse += 1
			_sag("        Anstoß: %s bei s=%.0f n=%.1f" % [f.hinweis, f.s, f.n])
		if f.hinweis != "":
			_stoss_t = _zeit
		for br: Dictionary in DampferFahrt._grenzen["oeffnungen"]:
			if (float(br["s"]) - alt) * (float(br["s"]) - f.s) <= 0.0:
				bruecken.append("%s (n %.1f, frei %.0f±%.0f)" % [br["name"], f.n, br["mitte"], br["halb"]])
		alt = f.s
	d.test_ruder = NAN
	_pruef((ziel_s - f.s) * dir <= 0.0, "gesteuert %.2f km in %.0f s, höchstens %.1f km/h, Schornstein %.0f %% geklappt, %d Anstöße, unter %s" % [absf(f.s - s0) / 1000.0, _zeit - t0, vmax * 3.6, klapp * 100.0, stoesse, ", ".join(bruecken)])


var _stoss_t := -9.0


func _lenke_zu(f: DampferFahrt, zs: float, dir: float, versatz := NAN) -> void:
	var zn: float = main.boats._reihe(main.boats._kurs[1 if dir > 0.0 else -1], zs) if is_nan(versatz) else versatz
	for br: Dictionary in DampferFahrt._grenzen["oeffnungen"]:
		var e := (float(br["s"]) - f.s) * dir
		if is_nan(versatz) and e > -40.0 and e < 230.0:
			zn = clampf(zn, float(br["mitte"]) - maxf(float(br["halb"]) - 11.0, 0.0), float(br["mitte"]) + maxf(float(br["halb"]) - 11.0, 0.0))
	var z: Vector2 = main.boats.punkt(zs, zn)
	var soll := (z - f.p).angle()
	var fehl := angle_difference(f.phi, soll)
	d.test_ruder = clampf(fehl * 2.6 - f.r * 38.0, -1.0, 1.0)


func _anlegen(halt: String, max_s: float) -> void:
	if d.zustand != Dampfer.STEUER:
		_pruef(false, "nicht am Ruder")
		return
	var f := d.fahrt
	var t0 := _zeit
	var dir := 1.0 if cos(f.phi - main.boats._richtung(f.s).angle()) > 0.0 else -1.0
	var m: Dictionary = main.boats._lage(d.b, halt, int(dir))
	var ufer := float(main.boats._liege[halt]["ufer"])
	while _zeit - t0 < max_s:
		var rest := (float(m["s"]) - f.s) * dir
		var stufe := 6 if rest > 260.0 else (5 if rest > 130.0 else (4 if rest > 25.0 else 3))
		if rest < 90.0 and f.grund.length() > 1.5:
			stufe = 3 if dir > 0.0 else 1
		if f.grund.dot(main.boats._richtung(f.s)) * dir < 0.5 and rest > 20.0:
			stufe = maxi(stufe, 5)
		while f.stufe != stufe and d._anlegen.is_empty():
			d.telegraf(signi(stufe - f.stufe))
		_lenke_zu(f, f.s + dir * 85.0, dir, lerpf(float(m["n"]) - ufer * 17.0, main.boats._reihe(main.boats._kurs[int(dir)], f.s + dir * 85.0), clampf((rest - 120.0) / 200.0, 0.0, 1.0)))
		await get_tree().process_frame
		if String(d.aktion.get("text", "")).begins_with("Anlegen") and String(d._anker.get("halt", "")) == halt:
			d.taste_test = true
			await _warte(0.3)
			break
	d.test_ruder = NAN
	var hilfe := _zeit - t0
	while _zeit - t0 < max_s + 240.0 and not d._anlegen.is_empty():
		await get_tree().process_frame
	await _warte(0.5)
	_pruef(d._liegt == halt and bool(d.b["jetzt"]["fest"]), "angelegt an %s: Hilfe nach %.0f s genommen, fest nach %.0f s, Abstand zur Solllage %.2f m" % [d._liegt, hilfe, _zeit - t0, absf(float(d.b["jetzt"]["s"]) - float(m["s"])) + absf(float(d.b["jetzt"]["n"]) - float(m["n"]))])


func _wenden(max_s: float, eng: bool) -> void:
	var f := d.fahrt
	var t0 := _zeit
	var von := cos(f.phi - main.boats._richtung(f.s).angle())
	var s0 := Vector2(f.s, f.n)
	var stoss := 0.0
	var seite := signf(f.n - (DampferFahrt.grenze("links", f.s) + DampferFahrt.grenze("rechts", f.s)) * 0.5) * signf(von) * (1.0 if eng else -1.0)
	while f.stufe != DampferFahrt.STOPP:
		d.telegraf(signi(DampferFahrt.STOPP - f.stufe))
	while _zeit - t0 < max_s:
		d.test_ruder = seite
		await get_tree().process_frame
		if f.hinweis != "":
			stoss += get_process_delta_time()
		if cos(f.phi - main.boats._richtung(f.s).angle()) * signf(von) < -0.96:
			break
	d.test_ruder = NAN
	_pruef(cos(f.phi - main.boats._richtung(f.s).angle()) * von < 0.0, "gewendet%s in %.0f s, dabei %.0f m abgetrieben, %.0f m quer, %.0f s mit Berührung" % [" zum nahen Ufer hin" if eng else "", _zeit - t0, absf(f.s - s0.x), absf(f.n - s0.y), stoss])


func _sperre(bs: float, dauer: float) -> void:
	var f := d.fahrt
	var dir := signf(bs - f.s)
	var t0 := _zeit
	var was := {}
	_sag("Eindringung bis hierher höchstens %.2f m (%s)" % [f.tiefste, f.tiefste_wo])
	f.tiefste = 0.0
	while f.stufe < 6:
		d.telegraf(1)
	while _zeit - t0 < dauer:
		_lenke_zu(f, f.s + dir * 95.0, dir)
		await get_tree().process_frame
		if f.hinweis != "":
			was[f.hinweis] = true
	d.test_ruder = NAN
	_pruef((bs - f.s) * dir > 15.0 and f.tiefste < 1.0, "Sperre bei s=%.0f: Schiffsmitte steht %.0f m davor, Winkel zum Fluss %.0f Grad, tiefste Eindringung %.2f m (%s), Hinweise %s" % [bs, (bs - f.s) * dir, rad_to_deg(float(d.b["jetzt"]["w"])), f.tiefste, f.tiefste_wo, str(was.keys())])


func _ramm(ds: float, zn: float, dauer: float) -> void:
	var f := d.fahrt
	var dir := 1.0 if cos(f.phi - main.boats._richtung(f.s).angle()) > 0.0 else -1.0
	var ziel: Vector2 = main.boats.punkt(f.s + dir * ds, zn)
	f.tiefste = 0.0
	var was := {}
	var t0 := _zeit
	while f.stufe < 6:
		d.telegraf(1)
	while _zeit - t0 < dauer:
		var soll: float = (ziel - f.p).angle() if f.p.distance_to(ziel) > 25.0 else f.phi
		d.test_ruder = clampf(angle_difference(f.phi, soll) * 2.6 - f.r * 38.0, -1.0, 1.0)
		await get_tree().process_frame
		if f.hinweis != "":
			was[f.hinweis] = true
	var tief := f.tiefste
	var halt := Vector2(f.s, f.n)
	while f.stufe > 0:
		d.telegraf(-1)
	d.test_ruder = 0.0
	t0 = _zeit
	while _zeit - t0 < 60.0:
		await get_tree().process_frame
	while f.stufe < 6:
		d.telegraf(1)
	t0 = _zeit
	while _zeit - t0 < 150.0:
		_lenke_zu(f, f.s + dir * 95.0, dir)
		await get_tree().process_frame
	d.test_ruder = NAN
	_pruef(tief < 1.0 and Vector2(f.s, f.n).distance_to(halt) > 60.0, "Rammen %s: tiefste Eindringung %.2f m, stand bei s=%.0f n=%.0f, nach dem Zurücksetzen frei bei s=%.0f n=%.0f" % [str(was.keys()), tief, halt.x, halt.y, f.s, f.n])


## Kleinster Abstand der Bordwände, während das andere Schiff nach Fahrplan herankommt
func _begegnung(k: String, max_s: float) -> void:
	var a := _schiff(k)
	var t0 := _zeit
	var nah := 1e9
	var warte := 0.0
	var vorbei := false
	var s0 := signf(float(a["jetzt"]["s"]) - d.fahrt.s)
	while d.fahrt.stufe != 4:
		d.telegraf(signi(4 - d.fahrt.stufe))
	while _zeit - t0 < max_s and not vorbei:
		d.test_ruder = clampf(-d.fahrt.r * 40.0, -1.0, 1.0)
		await get_tree().process_frame
		warte = maxf(warte, float(a.get("verzug", 0.0)))
		var l: Dictionary = a["jetzt"]
		var bo: Boats = main.boats
		var ac := bo._richtung(l["s"])
		var bug := (ac * cos(l["w"]) + Vector2(-ac.y, ac.x) * sin(l["w"])) * (float(a["d"]["laenge"]) * 0.5 - 3.0)
		var f := Vector2.from_angle(d.fahrt.phi) * (float(d.b["d"]["laenge"]) * 0.5 - 3.0)
		var p := bo.punkt(l["s"], l["n"])
		var g := Geometry2D.get_closest_points_between_segments(p - bug, p + bug, d.fahrt.p - f, d.fahrt.p + f)
		nah = minf(nah, g[0].distance_to(g[1]) - (float(a["d"]["rumpfbreite"]) + float(d.b["d"]["rumpfbreite"])) * 0.5)
		vorbei = signf(float(l["s"]) - d.fahrt.s) != s0 and absf(float(l["s"]) - d.fahrt.s) > 90.0
	d.test_ruder = NAN
	_pruef(nah > 0.0, "Begegnung mit %s: %s nach %.0f s, kleinster Abstand der Bordwände %.1f m, es hat bis zu %.0f s gewartet" % [k, "vorbei" if vorbei else "noch nicht vorbei", _zeit - t0, nah, warte])


func _heim(k: String, max_s: float) -> void:
	var b := _schiff(k)
	var t0 := _zeit
	var beruehrt := {}
	var vmax := 0.0
	while _zeit - t0 < max_s:
		await get_tree().process_frame
		if b["node"] == null:
			break
		var l: Dictionary = b["jetzt"]
		vmax = maxf(vmax, absf(float(l["vs"])))
		if not b.has("rueck") and not b.has("eigen"):
			break
		for a: Dictionary in main.boats.boats:
			if a == b or a["node"] == null or not a.has("jetzt"):
				continue
			var la: Dictionary = a["jetzt"]
			if absf(float(la["s"]) - float(l["s"])) < (float(a["d"]["laenge"]) + float(b["d"]["laenge"])) * 0.46 and absf(float(la["n"]) - float(l["n"])) < (float(a["d"]["rumpfbreite"]) + float(b["d"]["rumpfbreite"])) * 0.5:
				beruehrt[a["key"]] = true
	_pruef(not b.has("eigen") and beruehrt.is_empty() and (b["node"] == null or (not b.has("rueck"))), "%s wieder im Fahrplan nach %.0f s, höchstens %.1f km/h, Schiff %s, Berührungen %s" % [k, _zeit - t0, vmax * 3.6,
		"außer Sicht" if b["node"] == null else ("am Liegeplatz " + String(b["jetzt"].get("halt", "?")) if b["jetzt"]["fest"] else "unterwegs"), str(beruehrt.keys())])


func _pfeiler() -> void:
	## Waagerechte Strahlen quer zum Fluss, 2,5 m über dem Wasser: Wo stehen Pfeiler wirklich? Der Wagen reist von Brücke zu Brücke
	var bo: Boats = main.boats
	for br: Dictionary in (JSON.parse_string(FileAccess.get_file_as_string(DampferFahrt.GRENZEN)) as Dictionary)["oeffnungen"]:
		var c := bo.punkt(br["s"], br["mitte"])
		await main._teleport_to(c.x, c.y, String(br["name"]))
		await _warte(4.0)
		var frei := [99.0, 99.0]
		var lang := [1e9, -1e9]
		for i in range(-34, 35):
			var s := float(br["s"]) + i * 2.0
			var a := bo.punkt(s, br["mitte"])
			for k in 2:
				var z := bo.punkt(s, float(br["mitte"]) + (90.0 if k == 0 else -90.0))
				var y := bo.water_y(a.x, a.y) + 2.5
				var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(a.x, y, a.y), Vector3(z.x, y, z.y), 1))
				if hit.is_empty():
					continue
				var e := a.distance_to(Vector2(hit["position"].x, hit["position"].z))
				if e < float(br["halb"]) + 14.0:
					frei[k] = minf(frei[k], e)
					lang[0] = minf(lang[0], s - float(br["s"]))
					lang[1] = maxf(lang[1], s - float(br["s"]))
		_sag("Brücke %s: Plan %.0f±%.1f, halbe Länge %.0f; gemessen links %.1f, rechts %.1f, längs %.0f bis %.0f" % [br["name"], br["mitte"], br["halb"], br["lang"], frei[0], frei[1], lang[0], lang[1]])
