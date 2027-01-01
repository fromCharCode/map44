class_name MitfahrtTest
extends RefCounted
## Entwickler: Schritte für den Prüflauf zu Fuß (walk_test.gd), die das Mitfahren prüfen. Ein- und ausgestiegen wird mit der echten Taste.
##   ["uhr", Stunde]                Tageszeit stellen        ["wetter", n]
##   ["halt", "bahn"|"bus", max_s]  auf ein Fahrzeug mit offener Tür in der Nähe warten und die Figur vor die Tür stellen. Bahn: dahinter
##                                  "schmal" (NGT D12DD) oder "breit" (NGT DX DD)
##   ["bus_her", Abstand]           einen Linienbus so weit vor die nächste Haltestelle setzen, er fährt sie dann selbst an
##   ["stau", s]                    Taxi steht auf der Fahrbahn: Macht es Platz, wenn jemand dahinter wartet?
##   ["laden", s]                   warten, bis alle Kacheln geladen sind (echte Sekunden)
##   ["linien", Umkreis]            alle Buslinien im geladenen Netz rechnerisch abfahren: Wo verlieren Busse ihren Linienweg?
##   ["einsteigen"]                 Hinweis abwarten, Taste drücken
##   ["mitfahren", Halte, max_s]    so viele Haltestellen mitfahren, dabei Lage, Boden und Umgebung messen
##   ["aussteigen", max_s]          Halt anfordern und warten, bis die Figur auf festem Boden steht
##   ["berg", "Schwebebahn"|"Standseilbahn", oben?]  Hinweis am Standort prüfen: steht die Figur nach dem Hinlaufen richtig?
##   ["bank"]                       vor die nächste Bank stellen
##   ["beiseite"]                   Taxi steht im Weg: rückt es an den Rand, sobald die Figur wegsieht?
##   ["endstation"] Fahrzeug endet  ["stand"] nichts mehr vom Mitfahren übrig?
##   ["messen", s]  Bildzeit und Zeichenaufrufe mit und ohne Türen, Innenräume und Fahrgäste, im Wechsel am selben Ort
##   ["hinter"]                     auf den freien Platz setzen, von dem aus ein Fahrgast am nächsten ist, und ihn ansehen
##   ["bahntyp", "schmal"|"breit"]  neue Bahnen nur noch in dieser Bauart, die vorhandenen verschwinden
##   ["sofort_raus"]                Fahrt abbrechen wie beim Ausfall des Fahrzeugs
##   ["sitzpaar", n]                ein leeres Sitzpaar von vorn ansehen, die ersten n überspringen
##   ["gaeste"]                     wie viele gute Figuren und neue Sitze sind zu sehen?
##   ["platz", n] ["sicht", n] ["umsehen", gier°, nick°]
## Ausgabe: "LAUF ... OK" oder "LAUF ... FEHLER" mit Grund.


static func schritt(t: WalkTest, st: Array) -> void:
	var main: Node = t.main
	var m: Mitfahrt = main.mitfahrt
	var w: Walker = main.walker
	var baum := t.get_tree()
	match String(st[0]):
		"uhr":
			main.env_mgr.hours = float(st[1])
			await baum.create_timer(0.5).timeout
		"wetter":
			main.env_mgr.set_weather(int(st[1]))
			main.env_mgr.snap_weather()
		"halt":
			await _halt(t, String(st[1]), float(st[2]), String(st[3]) if st.size() > 3 else "")
		"bus_her":
			var p := w.global_position
			var wahl: Array = []
			for ri: int in main.traffic.bus_routes.size():
				var halte: Array = main.traffic.bus_routes[ri].get("stops", [])
				for k in range(1, halte.size() - 3):
					var d: float = (main.traffic.route_point(ri, float(halte[k][0])) as Vector2).distance_to(Vector2(p.x, p.z))
					if d < 260.0:
						wahl.append([d, ri, float(halte[k][0]), String(halte[k][3])])
			wahl.sort_custom(func(a: Array, b: Array) -> bool: return float(a[0]) < float(b[0]))
			var da := false
			for weiter: float in [0.0, 20.0, 45.0, 80.0, 120.0]:          # er darf nicht vor den Augen der Figur auftauchen
				for v: Array in wahl:
					if not da and main.traffic._place_bus(int(v[1]), float(v[2]) - float(st[1]) - weiter, p, true):
						da = true
						t._say("bus_her: Linie %s, Halt „%s“ in %.0f m, Anfahrt %.0f m, OK" % [main.traffic.bus_routes[int(v[1])]["ref"], v[3], v[0], float(st[1]) + weiter])
			if not da:
				t._say("bus_her: FEHLER, %d Halte in der Nähe" % wahl.size())
		"laden":
			var t0 := Time.get_ticks_msec()          # kopflos läuft die Spielzeit schneller, die Kacheln laden aber in echter Zeit
			while not main.world.all_loaded() and Time.get_ticks_msec() - t0 < float(st[1]) * 1000.0:
				await baum.process_frame
			t._say("laden: fertig %s nach %.0f s" % [str(main.world.all_loaded()), (Time.get_ticks_msec() - t0) / 1000.0])
		"stau":
			# Die Figur sieht ihr Taxi an, das auf der Fahrbahn steht: Rückt es zur Seite, sobald jemand dahinter festhängt?
			var vorher: Vector3 = main.player.global_position
			var zeit := 0.0
			var laengste := 0.0
			while zeit < float(st[1]) and main.player.global_position.distance_to(vorher) < 1.0:
				await baum.physics_frame
				zeit += t.get_physics_process_delta_time()
				for c: AICar in main.traffic.cars:
					if c.blocker == main.player:
						laengste = maxf(laengste, c.blocked_t)
			var nachher: Vector3 = main.player.global_position
			t._say("stau: %s nach %.0f s, Taxi %s -> %s, auf der Fahrbahn %s -> %s, längste Wartezeit dahinter %.0f s" % ["gerückt OK" if nachher.distance_to(vorher) >= 1.0 else "nicht gerückt",
				zeit, str(vorher.snapped(Vector3.ONE * 0.1)), str(nachher.snapped(Vector3.ONE * 0.1)), str(w.fahrbahn(vorher, 1.4)), str(w.fahrbahn(nachher, 1.4)), laengste])
		"linien":
			_linien(t, float(st[1]))
		"einsteigen":
			var zeit := 0.0
			while Erlebnisse.hinweis().is_empty() and zeit < 3.0:
				await baum.process_frame
				zeit += t.get_process_delta_time()
			var text := String(Erlebnisse.hinweis().get("text", "kein Hinweis"))
			if text == "kein Hinweis":
				t._say("einsteigen: FEHLER, kein Hinweis")          # ohne Angebot träfe die Taste das Taxi, und alle weiteren Schritte wären wertlos
				return
			await _taste(t, "leave_car")
			await baum.create_timer(1.0).timeout
			t._say("einsteigen „%s“: %s, Plätze %d, Platz %d %s" % [text, "OK" if m.aktiv() else "FEHLER", m.plaetze.size(), m.platz, _anzeige(m)])
		"mitfahren":
			await _mitfahren(t, int(st[1]), float(st[2]))
		"aussteigen":
			await _aussteigen(t, float(st[1]))
		"berg":
			for n in baum.get_nodes_in_group("bergbahn"):
				var g := n as Bergbahnen
				if String(g.name) != String(st[1]):
					continue
				var zeit := 0.0
				while g.faehrt() and zeit < 330.0:
					await baum.process_frame
					zeit += t.get_process_delta_time()
				await baum.create_timer(0.5).timeout
				var i := 0 if g.oben(0) == bool(st[2]) else 1
				t._say("berg %s: gewartet %.0f s, Wagen %d bei %s, Figur %s, Hinweis „%s“ %s" % [st[1], zeit, i, str(g.wagen(i).global_position.snapped(Vector3.ONE * 0.1)),
					str(w.global_position.snapped(Vector3.ONE * 0.01)), Erlebnisse.hinweis().get("text", ""), "OK" if bool(Erlebnisse.hinweis().get("taste", false)) else "FEHLER"])
		"bank":
			var best := {}
			var weit := INF
			var tile: Tile = main.world.tile_at(w.global_position.x, w.global_position.z)
			for f: Array in (tile.city.get("life", {}) as Dictionary).get("furniture", []):
				var d := Vector2(float(f[1]) - w.global_position.x, float(f[2]) - w.global_position.z).length()
				if String(f[0]) == "bench" and d < weit:
					var v := Basis(Vector3.UP, float(f[3])) * Vector3(0, 0, -0.9)
					var o := Vector3(float(f[1]) + v.x, main.world.height_at(float(f[1]), float(f[2])), float(f[2]) + v.z)
					var ort: Variant = main._stand(o, o.y)
					if ort != null:
						weit = d
						best = {"p": ort}
			if not best.is_empty():
				_stelle(w, best["p"])
			await baum.create_timer(1.0).timeout
			t._say("bank: %s, %.0f m entfernt, Figur %s" % ["OK" if not best.is_empty() else "FEHLER", weit, str(w.global_position.snapped(Vector3.ONE * 0.01))])
		"platz":
			if m.aktiv():
				m.platz = posmod(int(st[1]), m.plaetze.size())
				m._ueber = 1.0
				m.gier = float(m.plaetze[m.platz]["g"])
		"fenster":
			if not m.aktiv():
				return
			m.plaetze = m.plaetze.filter(func(q: Dictionary) -> bool: return not q.has("raum"))          # Hilfsplatz aus „sitzpaar“
			m.platz = m._naechster({})
			m._ueber = 1.0
			m.gier = float(m.plaetze[m.platz]["g"])
			m.nick = -0.05
			t._say("fenster: Platz %d, frei %.2f, Blick %.0f°" % [m.platz, float(m.plaetze[m.platz].get("frei", 0.0)), rad_to_deg(m.gier)])
		"hinter":
			var nah := INF
			for r: Array in m._neu:
				var g := (r[0] as Node).get_node_or_null("Gäste") as Fahrgaeste
				for s: Array in (g._sitze if g else []):
					var kopf := g.global_transform * ((s[0] as Vector3) + Vector3(0.0, 0.68, 0.0))
					for i in m.plaetze.size():
						var x := Mitfahrt.lage(m.plaetze[i]["n"])
						var v := x.basis.inverse() * (kopf - x * (m.plaetze[i]["p"] as Vector3))
						if not m.plaetze[i].get("steht", false) and v.length() > 0.62 and v.length() + absf(wrapf(atan2(-v.x, -v.z), -PI, PI)) * 0.25 < nah:
							nah = v.length() + absf(wrapf(atan2(-v.x, -v.z), -PI, PI)) * 0.25
							m.platz = i
							m.gier = atan2(-v.x, -v.z)
							m.nick = -0.12
			m._ueber = 1.0
			await baum.create_timer(0.8).timeout
			t._say("hinter: Platz %d, %.2f m" % [m.platz, nah])
		"bahntyp":
			main.trams.models = main.trams.models.filter(func(q: Dictionary) -> bool: return String(q["path"]).contains("dxdd") == (String(st[1]) == "breit"))
			for tr: TramUnit in main.trams.trams:
				if (tr.sec_half[0] < 6.1) != (String(st[1]) == "schmal"):
					tr.dead = true
		"sofort_raus":
			m._notausstieg("Prüflauf")
			await baum.create_timer(1.5).timeout
		"sitzpaar":
			var best := 0.0
			var wo := {}
			var weiter := 2 * int(st[1]) if st.size() > 1 else 0
			for r: Array in m._neu:
				var belegt: Array = (r[0] as Node).get_meta("belegt", [])
				for i in (r[1] as Array).size():
					var a: Vector3 = r[1][i][0]
					var vor: float = r[1][i][1]
					var paar := INF
					var platz := 1.5
					for j in (r[1] as Array).size():
						var b: Vector3 = r[1][j][0]
						if j != i and not (i in belegt) and not (j in belegt) and absf(a.z - b.z) < 0.05 and absf(a.x - b.x) < 0.6 and float(r[1][j][1]) == vor:
							paar = (a.x + b.x) * 0.5
						if (a.z - b.z) * vor > 0.3 and absf(a.x - b.x) < 0.6:
							platz = minf(platz, (a.z - b.z) * vor)
					if paar < INF and platz > 1.0 and weiter > 0:
						weiter -= 1
					elif paar < INF and platz > best:
						best = platz
						var weit := clampf(platz - 0.15, 0.55, 1.15)
						wo = {"n": r[0], "p": Vector3(paar * 0.92, a.y + 1.42, a.z - vor * weit), "g": PI if vor > 0.0 else 0.0, "raum": platz, "steht": true}
			if not wo.is_empty():
				m.plaetze.append(wo)
				m.platz = m.plaetze.size() - 1
				m._ueber = 1.0
				m.gier = wo["g"]
				m.nick = -0.62
			await baum.create_timer(0.8).timeout
			t._say("sitzpaar: %s, freier Raum davor %.2f m" % ["OK" if not wo.is_empty() else "FEHLER", best])
		"gaeste":
			var fein := 0
			var alle := 0
			var neu := 0
			for r: Array in m._neu:
				var g := (r[0] as Node).get_node_or_null("Gäste") as Fahrgaeste
				fein += g.anzahl_fein() if g else 0
				alle += g._sitze.size() if g else 0
				var q := (r[0] as Node).get_node_or_null("Sitze") as MultiMeshInstance3D
				neu += q.multimesh.instance_count if q and q.visible else 0
			t._say("gaeste: %d gute Figuren von %d Fahrgästen, %d neue Sitze, %d Regenkästen %s" % [fein, alle, neu, baum.get_nodes_in_group("trocken").size(), "OK" if (fein > 0 or alle == 0) and fein <= Fahrgaeste.HOECHSTENS else "FEHLER"])
		"sicht":
			m.sicht = int(st[1])
			main.cam_rig._glide = 0.0
			main.cam_rig._ride_d = 60.0
		"umsehen":
			m.umsehen(deg_to_rad(float(st[1])), deg_to_rad(float(st[2])))
		"endstation":
			# So tun, als ginge es für das Fahrzeug nicht weiter: Der Fahrgast muss auf festem Boden landen
			if m.aktiv() and m.fahrzeug is TramUnit or m.fahrzeug is BusCar:
				m.fahrzeug.set("dead", true)
			await baum.create_timer(2.5).timeout
			t._say("endstation: %s, Figur %s, über Gelände %.2f m, am Boden %s" % ["OK" if not m.aktiv() and w.active and w.is_on_floor() else "FEHLER", str(w.global_position.snapped(Vector3.ONE * 0.01)),
				w.global_position.y - main.world.height_at(w.global_position.x, w.global_position.z), w.is_on_floor()])
		"stand":
			# Nach einer Straßenwahl während der Fahrt darf nichts vom Mitfahren übrig sein
			var rest := 0
			for tr: TramUnit in main.trams.trams:
				rest += int(tr.mitfahrt or tr.doors.drinnen)
			for c in main.traffic.cars:
				rest += int(c is BusCar and (c as BusCar).mitfahrt)
			rest += m._trocken.size()
			t._say("stand: %s, Fahrgast %s, zu Fuß %s, Kamera im Fahrzeug %s, Fahrzeuge noch gebunden %d, Erlebnis „%s“" % ["OK" if rest == 0 and not m.aktiv() and main.cam_rig.fahrt == null and Erlebnisse.laeuft() == &"" else "FEHLER",
				m.aktiv(), w.active, main.cam_rig.fahrt != null, rest, Erlebnisse.laeuft()])
		"beiseite":
			# Figur schaut weg vom Taxi: Es muss Gleis und Fahrbahn freigeben
			var c: Vector3 = main.player.global_position
			var weg := w.global_position - c
			main.cam_rig.walk_yaw = atan2(-weg.x, -weg.z)
			await baum.create_timer(3.0).timeout
			var q: Vector3 = main.player.global_position
			t._say("beiseite: %s, Taxi %s -> %s, %.1f m, Neigung %.2f, auf der Fahrbahn %s, am Gleis %s" % ["OK" if not w.fahrbahn(q, 1.4) and not main._am_gleis(q, -main.player.global_transform.basis.z * 2.1, main.trams.gleise_nahe(q, 6.0)) else "FEHLER",
				str(c.snapped(Vector3.ONE * 0.1)), str(q.snapped(Vector3.ONE * 0.1)), c.distance_to(q), main.player.global_transform.basis.y.y, w.fahrbahn(q, 1.4), main._am_gleis(q, -main.player.global_transform.basis.z * 2.1, main.trams.gleise_nahe(q, 6.0))])
		"messen":
			await _messen(t, float(st[1]))
		_:
			t._say("unbekannter Schritt %s" % str(st))


static func _stelle(w: Walker, p: Vector3) -> void:
	w.global_position = p
	w.last_safe = p
	w.reset_physics_interpolation()


static func _taste(t: WalkTest, n: String) -> void:
	await t.get_tree().physics_frame
	Input.action_press(n)
	await t.get_tree().process_frame
	await t.get_tree().physics_frame
	await t.get_tree().process_frame
	Input.action_release(n)


static func _anzeige(m: Mitfahrt) -> String:
	return "[%s | %s | %s | %s]" % [m.anzeige.get("linie", ""), m.anzeige.get("ziel", ""), m.anzeige.get("halt", ""), m.anzeige.get("rest", "")]


static func _halt(t: WalkTest, was: String, hoechst: float, typ: String) -> void:
	var main: Node = t.main
	var w: Walker = main.walker
	var zeit := 0.0
	var gesehen := {}          # je Bus: Linie, kleinster Abstand, weiteste Türöffnung, Halte, Türen ohne Standplatz
	var vorher: Dictionary = main.traffic.stats.duplicate()
	while zeit < hoechst:
		await t.get_tree().physics_frame
		zeit += t.get_physics_process_delta_time()
		var tueren: Array = []
		var titel := ""
		if was == "bahn":
			for tr: TramUnit in main.trams.trams:
				if tr.dead or not tr.boarding() or tr.dwell < 5.0 or tr.head_pos.distance_to(w.global_position) > 420.0:
					continue
				if typ != "" and (typ == "schmal") != (tr.sec_half[0] < 6.1):
					continue
				for b: Node3D in tr.bodies:
					for d: Dictionary in tr.doors.tueren(b):
						if float(d["k"]) > 0.8:
							tueren.append(b.global_transform * Vector3(1.9, 0.3, float(d["z"])))
				titel = "Bahn %s" % str(tr.head_pos.snapped(Vector3.ONE))
				if not tueren.is_empty():
					break
		else:
			for c in main.traffic.cars:
				var bus := c as BusCar
				if bus == null:
					continue
				var id := bus.get_instance_id()
				if not gesehen.has(id):
					gesehen[id] = {"linie": bus.line, "von": zeit, "nah": INF, "tuer": 0.0, "halt": 0.0, "voll": 0}
				var g: Dictionary = gesehen[id]
				g["bis"] = zeit
				g["nah"] = minf(g["nah"], bus.pos.distance_to(w.global_position))
				g["tuer"] = maxf(g["tuer"], bus.door_open)
				g["halt"] += t.get_physics_process_delta_time() if bus.at_stop else 0.0
				if bus.line < 0 and not g.has("verloren") and bus.line != int(g["linie"]):
					g["verloren"] = "Linie %s verloren nach %.0f s bei %s, Weg %.0f m, Wegende %.0f m, Kante %d, Knoten %d" % [main.traffic.bus_routes[int(g["linie"])]["ref"], zeit, str(bus.pos.snapped(Vector3.ONE)), bus.line_s, bus.weg.s, bus.cur_edge, bus.cur_node]
				if bus.speed < 0.2 and not bus.at_stop:
					g["steht"] = float(g.get("steht", 0.0)) + t.get_physics_process_delta_time()
				g["jetzt"] = "Linie %d, Halt %d von %d, %.0f m davor, Tempo %.1f, Ort %s, Grenze „%s“ %d, vor ihm %s, Halteruhe %.0f, Platz %d" % [bus.line, bus.next_stop, bus.stops.size(), (float(bus.stops[bus.next_stop][0]) - bus.line_s) if bus.next_stop < bus.stops.size() else -1.0,
					bus.speed, str(bus.pos.snapped(Vector3.ONE)), bus._limit, bus._flow_why, str(bus.blocker) if is_instance_valid(bus.blocker) else "-", bus.hold_t, bus.slot]
				if not bus.at_stop or bus.door_open < 0.8 or bus.dwell_t < 4.0:
					continue
				g["voll"] += 1
				for d: Array in bus.tueren():
					tueren.append((d[0] as Node3D).global_transform * ((d[1] as Vector3) + Vector3(0.8, 0, 0)))
				titel = "Bus %s" % str(bus.pos.snapped(Vector3.ONE))
				break
		for p: Vector3 in tueren:
			var ort: Variant = main._stand(p, p.y)
			if ort != null:
				_stelle(w, ort as Vector3)
				await t.get_tree().create_timer(0.4).timeout
				t._say("halt %s nach %.0f s: OK, Figur vor der Tür %s" % [titel, zeit, str(w.global_position.snapped(Vector3.ONE * 0.01))])
				return
	var nb := 0
	for c in main.traffic.cars:
		nb += int(c is BusCar)
	for id: int in gesehen:
		t._say("   Bus %s" % str(gesehen[id]))
	for k: String in main.traffic.stats:
		if main.traffic.stats[k] != vorher.get(k, 0):
			t._say("   Verkehr %s: %s -> %s" % [k, str(vorher.get(k, 0)), str(main.traffic.stats[k])])
	t._say("halt %s: FEHLER, in %.0f s nichts gekommen (Bahnen %d, Busse %d)" % [was, hoechst, main.trams.trams.size(), nb])


static func _mitfahren(t: WalkTest, halte: int, hoechst: float) -> void:
	var main: Node = t.main
	var m: Mitfahrt = main.mitfahrt
	var w: Walker = main.walker
	var zeit := 0.0
	var gezaehlt := 0
	var offen := m._offen()
	var von := w.global_position
	var weg := 0.0
	var letzter := von
	var sprung := 0.0
	var ohne_boden := 0.0
	var tiefst := INF
	var ruck := 0.0
	var rel := Vector3.INF
	var namen: Array = []
	while zeit < hoechst and gezaehlt < halte and m.aktiv():
		# nach allen _process, sonst fehlte der Kamera der Weg dieses Bildes. Kopflos gibt es dieses Signal nicht
		await (t.get_tree().process_frame if DisplayServer.get_name() == "headless" else RenderingServer.frame_pre_draw)
		var dt := t.get_process_delta_time()
		zeit += dt
		var p := w.global_position
		var ds := p.distance_to(letzter)
		weg += ds
		sprung = maxf(sprung, ds - 25.0 * maxf(dt, 0.011))
		letzter = p
		if not main.world.has_ground(p.x, p.z):
			ohne_boden += dt
		else:
			tiefst = minf(tiefst, p.y - main.world.height_at(p.x, p.z))
		if m.aktiv() and m.sicht == Mitfahrt.INNEN and m._ueber >= 1.0 and main.cam_rig._glide <= 0.0:
			# Kamera gegen den Wagen: bleibt sie am Platz oder zittert sie?
			var l: Vector3 = Mitfahrt.lage(m.plaetze[m.platz]["n"]).affine_inverse() * main.cam_rig.cam.global_position
			if rel != Vector3.INF:
				ruck = maxf(ruck, l.distance_to(rel))
			rel = l
		var jetzt := m.aktiv() and m._offen()
		if jetzt and not offen:
			gezaehlt += 1
			m._melden()
			namen.append(String(m.anzeige.get("halt", "")))
		offen = jetzt
	t._say("mitfahren: %s, Halte %d von %d %s in %.0f s, Weg %.0f m, Luftlinie %.0f m, ohne Boden %.1f s, tiefster Stand über Boden %.2f m, größter Sprung %.2f m, Kamera zum Platz %.4f m, Taxi-Abstand %.0f m %s" % [
		"OK" if gezaehlt >= halte else "FEHLER", gezaehlt, halte, str(namen), zeit, weg, von.distance_to(letzter), ohne_boden, tiefst, maxf(sprung, 0.0), ruck, main._car_gap(), _anzeige(m)])


static func _aussteigen(t: WalkTest, hoechst: float) -> void:
	var main: Node = t.main
	var m: Mitfahrt = main.mitfahrt
	var w: Walker = main.walker
	if not m.aktiv():
		t._say("aussteigen: war schon ausgestiegen, Figur %s" % str(w.global_position.snapped(Vector3.ONE * 0.01)))
	else:
		await _taste(t, "leave_car")
	var zeit := 0.0
	while m.aktiv() and zeit < hoechst:
		await t.get_tree().process_frame
		zeit += t.get_process_delta_time()
	await t.get_tree().create_timer(2.0).timeout
	var p := w.global_position
	var ueber: float = p.y - main.world.height_at(p.x, p.z)
	t._say("aussteigen nach %.0f s: %s, Figur %s, am Boden %s, über Gelände %.2f m, sichtbar %s, Stöße %d, Kacheln fertig %s" % [zeit,
		"OK" if not m.aktiv() and w.active and w.is_on_floor() and w.visible else "FEHLER", str(p.snapped(Vector3.ONE * 0.01)), w.is_on_floor(), ueber, w.visible, w.knocks, main.world.all_loaded()])


static func _messen(t: WalkTest, dauer: float) -> void:
	var main: Node = t.main
	var vp := t.get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var teile: Array[GeometryInstance3D] = []
	var bahnen := 0
	for tr: TramUnit in main.trams.trams:
		bahnen += 1
		for b: Node3D in tr.bodies:
			for n in b.find_children("*", "GeometryInstance3D", true, false):
				if String(n.name).get_slice("_", 0) in ["Door", "DoorLamp", "DoorShade", "Inlet", "Interior"] or String(n.get_parent().name) == "Gäste":
					teile.append(n)
	var busse := 0
	for c in main.traffic.cars:
		if c is BusCar:
			busse += 1
			for n in (c as Node).find_children("*", "MultiMeshInstance3D", true, false):
				teile.append(n)
	var werte := [[0.0, 0.0, 0.0, 0.0, 0], [0.0, 0.0, 0.0, 0.0, 0]]
	for runde in 8:
		var mit := runde % 2 == 0
		for n in teile:
			if is_instance_valid(n):
				n.layers = 1 if mit else 0
		await t.get_tree().create_timer(0.4).timeout
		var zeit := 0.0
		while zeit < dauer / 8.0:
			await t.get_tree().process_frame
			zeit += t.get_process_delta_time()
			var r: Array = werte[0 if mit else 1]
			r[0] += t.get_process_delta_time()          # die Grafikzeit meldet Metal nicht
			r[1] += RenderingServer.viewport_get_measured_render_time_cpu(vp)
			r[2] += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
			r[3] += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000.0
			r[4] += 1
	for n in teile:
		if is_instance_valid(n):
			n.layers = 1
	for k in 2:
		var r: Array = werte[k]
		var z := maxf(float(r[4]), 1.0)
		t._say("messen %s: %.1f Bilder/s, Prozessor %.2f ms, Zeichenaufrufe %.0f, Dreiecke %.0f Tsd. (%d Bilder, %d Bahnen, %d Busse, %d Teile)" % ["mit neuen Teilen" if k == 0 else "ohne", z / maxf(r[0], 0.001), r[1] / z, r[2] / z, r[3] / z, r[4], bahnen, busse, teile.size()])


static func _linien(t: WalkTest, umkreis: float) -> void:
	var tr: Traffic = t.main.traffic
	var net := tr.flow.net
	var mitte := Vector2(t.main.walker.global_position.x, t.main.walker.global_position.z)
	for neu: bool in [false, true]:
		var fahrten := 0
		var verloren := {}
		var falsch := 0
		var umwege := 0
		var laengste := 0.0
		var us := 0
		for ri in tr.bus_routes.size():
			var cum: PackedFloat32Array = tr.bus_routes[ri]["cum"]
			var ab := 20.0
			while ab < cum[cum.size() - 1] - 300.0:
				var q := tr.route_point(ri, ab)
				ab += 400.0
				if q.distance_to(mitte) > umkreis:
					continue
				var hit := tr._edge_near(q, (tr.route_point(ri, ab - 394.0) - q).normalized(), 8.0)
				if hit.is_empty():
					continue
				fahrten += 1
				var de: int = int(hit[0]) * 2 + (0 if int(hit[1]) == 1 else 1)
				var w := BusCar.Linienweg.new(ri, ab - 400.0)
				w.dazu(tr, de)
				var weg := 0.0
				var neben := 0.0
				while weg < 1500.0 and w.s < cum[cum.size() - 1] - 60.0:
					var np: Array = tr.nodes[net.dir_node(de)]["pos"]
					var ort := Vector2(float(np[0]), float(np[2]))
					if ort.distance_to(mitte) > umkreis:
						break
					var nx := -1
					if neu:
						var t0 := Time.get_ticks_usec()
						nx = w.naechste(tr, de)
						us = maxi(us, Time.get_ticks_usec() - t0)
					else:
						nx = _alt(tr, ri, de, w.s)
					if nx < 0:
						var aus: Array = tr.out_edges.get(net.dir_node(de), [])
						var nah := tr.route_project(ri, ort, w.s - 5.0, w.s + 60.0)
						var name_ := "%s bei %s (%d Straßen, %d erlaubt, Linie %.0f m daneben)" % [tr.bus_routes[ri]["ref"], str(ort.snapped(Vector2.ONE * 5.0)), aus.size(), net.turn_to[de].size(), nah[1]]
						verloren[name_] = int(verloren.get(name_, 0)) + 1
						break
					net.ensure_node(net.dir_node(de))
					if not net.linked(de, nx):
						falsch += 1
						if net.turn_to[de].is_empty():
							break
						nx = net.turn_to[de][0]
					w.dazu(tr, nx)
					var l := float(tr.edges[nx >> 1]["len"])
					weg += l
					if w.umweg.is_empty():
						umwege += 1 if neben > 0.0 else 0
						laengste = maxf(laengste, neben)
						neben = 0.0
					else:
						neben += l
					de = nx
		var summe := 0
		for k: String in verloren:
			summe += int(verloren[k])
		t._say("linien %s: %d Fahrten, %d verlieren die Linie, %d falsch abgebogen, %d Umwege, der längste %.0f m, Suche höchstens %.1f ms, Orte %d: %s" % ["neu" if neu else "alt", fahrten, summe, falsch, umwege, laengste, us / 1000.0,
			verloren.size(), str(verloren.keys().slice(0, 14))])


## Regel bis 0.8: nur die Ausfahrt direkt am Linienweg, sonst ist die Linie verloren
static func _alt(tr: Traffic, ri: int, last: int, s: float) -> int:
	var opts: Array = tr.out_edges.get(tr.flow.net.dir_node(last), [])
	var ways := 0
	for o: Array in opts:
		if int(o[0]) != last >> 1:
			ways += 1
	var best := -1
	var best_d := 14.0 if ways != 1 else 40.0
	for o: Array in opts:
		if int(o[0]) == last >> 1 and opts.size() > 1:
			continue
		var q := BusCar.Linienweg._bei(tr.edge_points(int(o[0]), int(o[1])), minf(14.0, float(tr.edges[int(o[0])]["len"])))
		var pr := tr.route_project(ri, q, s - 5.0, s + 60.0)
		if float(pr[1]) < best_d:
			best_d = float(pr[1])
			best = int(o[0]) * 2 + (0 if int(o[1]) == 1 else 1)
	return best
