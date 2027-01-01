class_name WalkTest
extends Node
## Entwickler: Prüflauf zu Fuß mit der echten Figur, Kollision und Kamera.
##   godot --path . -- --drive=x,z --walktest=<json>
## Datei: Liste von Schritten, der Reihe nach abgearbeitet:
##   ["ort", x, z, "Name"]  Wagen versetzen (wie F3)      ["raus"] aussteigen     ["rein"] einsteigen
##   ["fahr", [[x, z], …], km/h, max_s]  mit dem Wagen den Punkten folgen und am letzten anhalten      ["dreh", gier°] Wagen auf der Stelle ausrichten
##   ["geh", x, z, rennen, max_s]  Luftlinie laufen        ["ruf"] Taxi rufen      ["warte", s]
##   ["blick", gier°, nick°, modus]  Kamera               ["bild", pfad]          ["figur", n]
##   ["erlebnis", id, s, Taste, "bleib"]  Angebot aus erlebnisse.gd starten, Taste so lange halten, ohne "bleib" danach beenden;
##   ["erlebnis", "ende"]  das laufende beenden
##   ["setz", x, z, y]  Figur versetzen (nur zum Prüfen, z. B. ans Ufer); y nur dort nötig, wo ein Bau über dem Gelände steht
## Weitere Schritte zum Mitfahren (Bahn, Bus, Bergbahn, Bank): dev/mitfahrt_test.gd
## Ausgabe je Schritt: Ort, Höhe über dem sichtbaren Boden, Stufen, Hänger, Zusammenstöße.

var main: Node
var steps: Array = []


func start(m: Node, args: Dictionary) -> void:
	main = m
	steps = JSON.parse_string(FileAccess.get_file_as_string(String(args["walktest"])))
	_run()


func _say(t: String) -> void:
	print("LAUF ", t, "   [%.0f s]" % (Time.get_ticks_msec() / 1000.0))


func _run() -> void:
	while not main.ready_to_play or main.walker == null or not main.world.has_ground(main.player.global_position.x, main.player.global_position.z):
		await get_tree().process_frame
	await get_tree().create_timer(1.0).timeout
	var w: Walker = main.walker
	for st: Array in steps:
		match String(st[0]):
			"ort":
				await main._teleport_to(float(st[1]), float(st[2]), String(st[3]))
				await get_tree().create_timer(1.5).timeout
				_say("ort %s: Wagen bei %s" % [st[3], str(main.player.global_position.snapped(Vector3.ONE * 0.1))])
			"raus":
				main._leave_car()
				await get_tree().create_timer(1.0).timeout
				_say("raus: aktiv %s, Figur %s, Lücke zum Wagen %.2f m, am Boden %s" % [w.active, str(w.global_position.snapped(Vector3.ONE * 0.01)), main._car_gap(), w.is_on_floor()])
			"rein":
				var g: float = main._car_gap()
				if g < main.ENTER_R:
					main._board()
				await get_tree().create_timer(1.0).timeout
				_say("rein: Lücke war %.2f m, zu Fuß %s, Wagen %s geparkt %s" % [g, w.active, str(main.player.global_position.snapped(Vector3.ONE * 0.1)), main.player.parked])
			"fahr":
				await _fahr(st)
			"dreh":
				main.player.global_transform = Transform3D(Basis(Vector3.UP, deg_to_rad(float(st[1]))), main.player.global_position + Vector3.UP * 0.1)
				main.player.reset_physics_interpolation()
				await get_tree().create_timer(1.0).timeout
			"geh":
				await _go(w, st)
			"ruf":
				var t0 := Time.get_ticks_usec()
				main._call_taxi()
				var us := Time.get_ticks_usec() - t0
				await get_tree().create_timer(1.5).timeout
				var p: Vector3 = main.player.global_position
				_say("ruf: %.1f ms, Taxi %s, %.1f m entfernt, Neigung %.2f, Tempo %.2f, Räder %d" % [us / 1000.0, str(p.snapped(Vector3.ONE * 0.1)), main._car_gap(), main.player.global_transform.basis.y.y, main.player.linear_velocity.length(), main.player.grounded])
			"zurwagentuer":
				var c: Transform3D = main.player.global_transform
				var q: Vector3 = c * Vector3(-1.6, 0, 0.1)
				await _go(w, ["geh", q.x, q.z, true, 60.0])
			"warte":
				await get_tree().create_timer(float(st[1])).timeout
			"blick":
				main.cam_rig.walk_yaw = deg_to_rad(float(st[1]))
				main.cam_rig.walk_pitch = deg_to_rad(float(st[2]))
				main.cam_rig.walk_mode = int(st[3])
			"taste":
				# echte Eingabe über die Aktionen, wie Tastatur und Gamepad sie auslösen
				var p0 := w.global_position
				var c0: float = main.cam_rig.walk_yaw
				await get_tree().physics_frame   # am Bildanfang drücken wie echte Eingaben, sonst ist „gerade gedrückt“ schon vorbei
				for n: String in String(st[1]).split("+"):
					Input.action_press(n)
				var top := p0.y
				var te := 0.0
				while te < float(st[2]):
					await get_tree().physics_frame
					te += get_physics_process_delta_time()
					top = maxf(top, w.global_position.y)
				for n2: String in String(st[1]).split("+"):
					Input.action_release(n2)
				await get_tree().create_timer(0.7).timeout
				var mv := w.global_position - p0
				var f := Vector2(-sin(c0), -cos(c0))
				_say("taste %s %.1f s: zu Fuß %s, Blickmodus %d, Weg vor %.1f m, rechts %.1f m, höchster Punkt +%.2f m, Figur %d" % [st[1], float(st[2]), w.active,
					main.cam_rig.walk_mode, mv.x * f.x + mv.z * f.y, mv.x * -f.y + mv.z * f.x, top - p0.y, w.figure()])
			"gegenspur":
				# Figur 22 m vor dem Wagen auf die Gegenspur stellen und zusehen, ob der Verkehr hält
				var c1: Transform3D = main.player.global_transform
				var q1: Vector3 = c1 * Vector3(-3.3, 0, -22.0)
				w.global_position = Vector3(q1.x, q1.y + 0.2, q1.z)
				w.reset_physics_interpolation()
				var tw := 0.0
				var held := {}
				var close := 99.0
				var kk := w.knocks
				while tw < float(st[1]):
					await get_tree().physics_frame
					tw += get_physics_process_delta_time()
					for a in main.traffic.cars:
						var c2 := a as AICar
						var d := c2.world_pos().distance_to(w.global_position)
						if d < 16.0:
							close = minf(close, d - c2.length * 0.5)
							if absf(c2.speed) < 0.3:
								held[c2.uid] = true
				_say("gegenspur %.0f s: auf Fahrbahn %s, haltende Autos %d, kleinster Abstand zur Stoßstange %.1f m, Stöße %d, Autos ringsum %d" % [tw, w.on_road, held.size(), close, w.knocks - kk, main.traffic.cars.size()])
			"erlebnis":
				await _erlebnis(w, st)
			"hilfe":
				main.help_overlay.toggle()
				await get_tree().create_timer(0.8).timeout
			"figur":
				w.set_figure(int(st[1]))
			"setz":
				var y: float = float(st[3]) if st.size() > 3 else float(main.world.height_at(float(st[1]), float(st[2])))
				w.global_position = Vector3(float(st[1]), y + 0.1, float(st[2]))
				w.last_safe = w.global_position
				w.reset_physics_interpolation()
				await get_tree().create_timer(2.0).timeout
			"bild":
				for i in 20:
					await get_tree().process_frame
				get_viewport().get_texture().get_image().save_jpg(String(st[1]), 0.9)
			_:
				await MitfahrtTest.schritt(self, st)
	_say("ENDE")
	get_tree().quit()


var _erl := &""


func _erlebnis(w: Walker, st: Array) -> void:
	var e: GDScript = load("res://scripts/erlebnisse.gd")
	var liste: Dictionary = e.get("_liste")
	w.override_input = false
	if String(st[1]) != "ende":
		_erl = StringName(st[1])
		if not liste.has(_erl):
			_say("erlebnis %s: nicht angemeldet, bekannt %s" % [_erl, liste.keys()])
			return
		var weit := (((liste[_erl] as Dictionary)["ort"] as Callable).call() as Vector3).distance_to(w.global_position)
		_say("erlebnis %s: %.2f m entfernt (Reichweite %.1f), Text '%s'" % [_erl, weit, liste[_erl]["reichweite"], ((liste[_erl] as Dictionary)["text"] as Callable).call()])
		e.call("starten", main, _erl)
		if String(st[3]) != "":
			Input.action_press(String(st[3]))
		var t := 0.0
		while t < float(st[2]):
			await get_tree().physics_frame
			t += get_physics_process_delta_time()
			if (liste[_erl] as Dictionary).has("eingabe"):
				((liste[_erl] as Dictionary)["eingabe"] as Callable).call(get_physics_process_delta_time())
		if String(st[3]) != "":
			Input.action_release(String(st[3]))
		if (liste[_erl] as Dictionary).has("eingabe"):
			((liste[_erl] as Dictionary)["eingabe"] as Callable).call(0.0)
		await get_tree().create_timer(3.0).timeout
		_say("erlebnis %s läuft: Figur %s, am Boden %s, Anzeige %s" % [_erl, str(w.global_position.snapped(Vector3.ONE * 0.01)), w.is_on_floor(), str(e.call("anzeige"))])
		if st.size() > 4:
			return
	if liste.has(_erl) and e.call("laeuft") != &"":
		((liste[_erl] as Dictionary)["ende"] as Callable).call(main)
		e.call("beendet", _erl)
	await get_tree().create_timer(1.0).timeout
	_say("erlebnis %s beendet: Figur %s, am Boden %s" % [_erl, str(w.global_position.snapped(Vector3.ONE * 0.01)), w.is_on_floor()])


func _go(w: Walker, st: Array) -> void:
	var goal := Vector2(float(st[1]), float(st[2]))
	w.override_input = true
	w.test_run = bool(st[3])
	var t := 0.0
	var stuck := 0.0
	var worst := 0.0
	var lo := 99.0
	var y0 := w.global_position.y
	var s0 := w.steps_up
	var k0 := w.knocks
	var from := w.global_position
	var way := 0.0
	var last := from
	while t < float(st[4]):
		var me := Vector2(w.global_position.x, w.global_position.z)
		var d := goal - me
		if d.length() < 0.5:
			break
		w.test_dir = d.normalized()
		if main.cam_rig.walk_mode != 2 or true:
			main.cam_rig.walk_yaw = lerp_angle(main.cam_rig.walk_yaw, atan2(-d.x, -d.y), 0.04)
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		if w.speed < 0.3 and w._down <= 0.0:
			stuck += dt
		way += Vector2(w.global_position.x - last.x, w.global_position.z - last.z).length()
		last = w.global_position
		var over: float = w.global_position.y - main.world.height_at(last.x, last.z)
		worst = maxf(worst, over)
		lo = minf(lo, over)
	w.test_dir = Vector2.ZERO
	var rest := goal.distance_to(Vector2(w.global_position.x, w.global_position.z))
	_say("geh nach (%.0f, %.0f): %s, Rest %.1f m, %.1f s, Weg %.1f m, Höhe %.2f -> %.2f, über Boden %.2f..%.2f, Stufen %d, steht %.1f s, Stöße %d, Fahrbahn %s, Belag %s" % [
		goal.x, goal.y, "ANGEKOMMEN" if rest < 0.6 else "NICHT DA", rest, t, way, y0, w.global_position.y, lo, worst, w.steps_up - s0, stuck, w.knocks - k0, w.on_road, w._matter])
	w.override_input = false


## Wagen über die Eingaben (Lenkung, Gas, Bremse) an einer Punktfolge entlang: dieselbe Physik wie beim Spielen, Schäden bleiben an
func _fahr(st: Array) -> void:
	var auto: PlayerCar = main.player
	var pts: PackedVector2Array = []
	for q: Array in st[1]:
		pts.append(Vector2(float(q[0]), float(q[1])))
	var tempo := float(st[2]) / 3.6
	auto.override_input = true
	var t := 0.0
	var i := 0
	var steht := 0.0
	var ab := 0.0            # größte Abweichung vom Weg
	var ruck := 0.0          # größter Sprung der Geschwindigkeit je Bild (Zusammenstoß)
	var wo := Vector2.ZERO
	var v0 := auto.linear_velocity
	var lo := 99.0
	var hi := -99.0
	while t < float(st[3]):
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		var p := auto.global_position
		var me := Vector2(p.x, p.z)
		while i < pts.size() - 1 and me.distance_to(pts[i + 1]) <= me.distance_to(pts[i]):
			i += 1
		if i > 0 and i < pts.size() - 1:
			ab = maxf(ab, minf(me.distance_to(Geometry2D.get_closest_point_to_segment(me, pts[i - 1], pts[i])), me.distance_to(Geometry2D.get_closest_point_to_segment(me, pts[i], pts[i + 1]))))
		var rest := me.distance_to(pts[i])
		var j := i
		while j < pts.size() - 1:
			rest += pts[j].distance_to(pts[j + 1])
			j += 1
		var v := auto.linear_velocity.length()
		var sprung := Vector2(auto.linear_velocity.x - v0.x, auto.linear_velocity.z - v0.z).length()
		if sprung > ruck:
			ruck = sprung
			wo = me
		v0 = auto.linear_velocity
		var over: float = p.y - float(main.world.height_at(p.x, p.z))
		lo = minf(lo, over)
		hi = maxf(hi, over)
		if rest < 1.2 and i == pts.size() - 1:
			break
		# Zielpunkt 3,5 m voraus
		var ziel := pts[i]
		var weit := 0.0
		j = i
		while j < pts.size() - 1 and weit < 3.5:
			weit += pts[j].distance_to(pts[j + 1])
			j += 1
		ziel = pts[j]
		var vorn := -auto.global_transform.basis.z
		var hin := Vector3(ziel.x - p.x, 0, ziel.y - p.z).normalized()
		var ang := atan2(vorn.cross(hin).y, vorn.dot(hin))
		auto.in_steer = clampf(-ang * 2.0, -1.0, 1.0)
		var soll := minf(tempo, sqrt(2.0 * 1.6 * maxf(rest - 0.8, 0.05)))
		auto.in_throttle = 0.35 if v < soll else 0.0
		auto.in_brake = clampf((v - soll) * 0.35, 0.0, 0.8) if v > soll + 0.3 else 0.0
		if v < 0.3 and t > 2.0:
			steht += dt
	auto.in_throttle = 0.0
	auto.in_steer = 0.0
	while auto.linear_velocity.length() > 0.25 and t < float(st[3]) + 4.0:
		auto.in_brake = 0.6
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	auto.in_brake = 0.0
	auto.override_input = false
	var ende := Vector2(auto.global_position.x, auto.global_position.z)
	_say("fahr nach (%.0f, %.0f): %s, Rest %.1f m, %.1f s, neben dem Weg höchstens %.2f m, größter Ruck %.2f m/s bei (%.0f, %.0f), Wagen über Boden %.2f..%.2f, steht %.1f s" % [
		pts[-1].x, pts[-1].y, "ANGEKOMMEN" if ende.distance_to(pts[-1]) < 2.5 else "NICHT DA", ende.distance_to(pts[-1]), t, ab, ruck, wo.x, wo.y, lo, hi, steht])
