class_name WalkTest
extends Node
## Entwickler: Prüflauf zu Fuß mit der echten Figur, Kollision und Kamera.
##   godot --path . -- --drive=x,z --walktest=<json>
## Datei: Liste von Schritten, der Reihe nach abgearbeitet:
##   ["ort", x, z, "Name"]  Wagen versetzen (wie F3)      ["raus"] aussteigen     ["rein"] einsteigen
##   ["geh", x, z, rennen, max_s]  Luftlinie laufen        ["ruf"] Taxi rufen      ["warte", s]
##   ["blick", gier°, nick°, modus]  Kamera               ["bild", pfad]          ["figur", n]
##   ["setz", x, z]  Figur versetzen (nur zum Prüfen, z. B. ans Ufer)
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
			"hilfe":
				main.help_overlay.toggle()
				await get_tree().create_timer(0.8).timeout
			"figur":
				w.set_figure(int(st[1]))
			"setz":
				var y: float = main.world.height_at(float(st[1]), float(st[2]))
				w.global_position = Vector3(float(st[1]), y + 0.1, float(st[2]))
				w.last_safe = w.global_position
				w.reset_physics_interpolation()
				await get_tree().create_timer(2.0).timeout
			"bild":
				for i in 20:
					await get_tree().process_frame
				get_viewport().get_texture().get_image().save_jpg(String(st[1]), 0.9)
	_say("ENDE")
	get_tree().quit()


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
