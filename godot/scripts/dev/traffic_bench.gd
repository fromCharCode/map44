class_name TrafficBench
extends Node
## Verkehrs-Prüfstand (ohne Fenster): godot --headless --path godot --fixed-fps 60 -- --trafficbench=300 [--drive=x,z]
## Misst Überschneidungen zwischen KI-Fahrzeugen, Rotlichtverstöße, Kreuzungs-Patts und Fahrleistung.

var main: Node
var traffic: Traffic
var duration := 300.0
var t := 0.0
var frame := 0
var pairs := {}             # "a-b" -> true (bereits gezählt)
var overlaps: Array = []    # [t, pos]
var red_runs := 0
var yellow_runs := 0
var entered_seen := {}
var wait_long := {}         # uid -> Wartezeit an Kreuzung
var deadlocks := {}
var speed_sum := 0.0
var speed_n := 0
var max_cars := 0
var stops_served := 0
var last_stop := {}
var _report_t := 0.0
var bus_halts := 0
var phys_ms := 0.0
var phys_n := 0
var bus_at := {}
var bus_lost := {}


var shot_dir := ""
var shot_every := 20.0
var _shot_t := 0.0
var _shot_n := 0
var cams: Array = []          # [[x, z, yaw, pitch, h], ...] – reihum
var bench_cam: Camera3D


func setup_cam(spec: String, dir: String) -> void:
	for part in spec.split(";"):
		var v := part.split(",")
		if v.size() >= 5:
			cams.append([float(v[0]), float(v[1]), float(v[2]), float(v[3]), float(v[4])])
	shot_dir = dir
	if not cams.is_empty():
		bench_cam = Camera3D.new()
		bench_cam.fov = 70.0
		bench_cam.far = 3000.0
		add_child(bench_cam)
		_place_cam(0)
		bench_cam.make_current()


func _place_cam(i: int) -> void:
	var c: Array = cams[i % cams.size()]
	var w := traffic.terrain as World
	var y := (w.height_at(float(c[0]), float(c[1])) if w else 0.0) + float(c[4])
	bench_cam.global_position = Vector3(float(c[0]), y, float(c[1]))
	bench_cam.rotation = Vector3(deg_to_rad(float(c[3])), deg_to_rad(float(c[2])), 0.0)
	if w:
		w.focus = bench_cam.global_position


func start(m: Node, tr: Traffic, secs: float) -> void:
	main = m
	traffic = tr
	duration = secs
	traffic.ignore_player = true
	# Der erste Fremdunfall fiele sonst in jede Messung und machte aus der Stauprüfung eine Unfallprüfung. --unfall lässt ihn zu
	traffic.accidents_enabled = OS.get_cmdline_user_args().has("--unfall")
	var p := traffic.player as RigidBody3D
	p.freeze = true
	way_at = float(main.args.get("imweg", -1.0))
	way_from = p.global_position
	p.global_position += Vector3(0, 60.0, 0)
	# Neben die Fahrbahn. Für den Verkehr ändert das nur den Mittelpunkt: Der Spieler schwebt und wird nicht beachtet.
	var pc = load("res://scripts/dev/ped_count.gd")
	if pc != null and main.peds != null:
		walkers = pc.new()
		walkers.center = Vector2(p.global_position.x, p.global_position.z)
		p.global_position += pc.beside(main.world, p.global_position)
	# Ursachenzählung am Anfang jeder Schlange. Läufe zum Vergleich: --peds=0 (ohne Fußgänger), --trams=0 (ohne Bahnen)
	var jl = load("res://scripts/dev/jam_log.gd")
	if jl != null:
		jam = jl.new()
		jam.flow = traffic.flow
		jam.center = Vector2(p.global_position.x, p.global_position.z)
		jam.car_of = traffic.car_at
	gaps.traffic = traffic
	gaps.center = Vector2(p.global_position.x, p.global_position.z)
	gaps.lines = String(main.args.get("buslines", "")).split(",", false)
	print("TRAFFICBENCH Start: %.0f s, Ziel %d Autos, %d Busse, Fremdunfälle %s" % [duration, traffic.target_count, traffic.bus_target, "an" if traffic.accidents_enabled else "aus"])


const WALL_MAX := 400000         # ms seit Programmstart
var own_us := 0
var walkers = null               # Fußgänger auf der Fahrbahn (ped_count.gd)
var jam = null                   # wer hält die Schlangen auf (jam_log.gd)
var metrics = preload("res://scripts/dev/traffic_metrics.gd").new()
var mw = preload("res://scripts/dev/mw_metrics.gd").new()    # Autobahn: Tempo je Streifen, Bremsungen, Halte
var tubes = null                 # Verkehr in den Tunneln (tunnel_verkehr.gd)
var stand = null                 # Hindernis auf der Autobahn (mw_stand.gd)
var gaps = preload("res://scripts/dev/pass_gap.gd").new()   # Abstand beim Begegnen, --buslines=61,333 setzt Linienbusse dazu


func _process(_delta: float) -> void:
	if stand != null and stand.person:
		process_priority = -10                    # nach Peds, vor Traffic
		stand._person()


func _physics_process(delta: float) -> void:
	var _t0 := Time.get_ticks_usec()
	_bench(delta)
	if main.args.has("mitfahren") and t > 6.0:
		mw.ride(traffic, float(main.args["mitfahren"]) / 3.6, delta)
	if stand == null and (main.args.has("stehen") or main.args.has("notbremsung")) and t > 6.0:
		stand = preload("res://scripts/dev/mw_stand.gd").new()
		stand.setup(traffic, main.args)
	if stand != null and stand.step(delta):
		stand.result()
		stand = null
		duration = 0.0
		main.args.erase("stehen")
		main.args.erase("notbremsung")
	own_us += Time.get_ticks_usec() - _t0


var way_at := -1.0               # --imweg=<s>: ab dann steht der Spieler mitten in der nächsten engen Straße
var way_from := Vector3.ZERO
var way_on := -1.0               # seit wann er dort steht
var way_hits := {}               # uid -> [t, Tempo, Ort]
var way_tilt := 0.0              # größte Schräglage (Grad) eines Wagens beim Zurücksetzen
var way_back := {}               # uid -> true, hat zurückgesetzt


## Setzt den Spieler in die nächste Gasse, sobald dort niemand fährt, und misst dann, ob ihn jemand berührt
func _in_the_way() -> void:
	var p := traffic.player as RigidBody3D
	var fl := traffic.flow
	var net := fl.net
	if way_on < 0.0:
		if t < way_at:
			return
		var best := -1
		var where := Vector2.ZERO
		var near := INF
		for de in net.de_lane.size():
			var l := net.de_lane[de]
			if l < 0 or net.l_al[l] == 0 or net.len_[l] < 12.0:
				continue
			var q := net.project(l, way_from.x, way_from.z)
			var x := clampf(q.x, 4.0, net.len_[l] - 4.0)
			var d := net.at(l, x).distance_to(Vector3(way_from.x, net.at(l, x).y, way_from.z))
			if d < near:
				near = d
				best = l
				where = Vector2(x, 0.0)
		if best < 0:
			return
		var at := net.at(best, where.x)
		for c in traffic.cars:
			if (c as AICar).world_pos().distance_to(at) < 14.0:
				return
		var dir := net.dir_at(best, where.x)
		way_on = t
		traffic.ignore_player = false
		p.global_transform = Transform3D(Basis(Vector3.UP, atan2(-dir.x, -dir.y)), at + Vector3(0, 0.5, 0))
		p.linear_velocity = Vector3.ZERO
		print("IMWEG t=%.0f s: Spieler steht auf %s bei (%.0f, %.0f)" % [t, net.edges[net.l_de[best] >> 1].get("name", ""), at.x, at.z])
		return
	if fl.player_in.is_empty():
		return
	var m := Vector2(fl.player_in[0], fl.player_in[1])
	var f := Vector2(fl.player_in[2], fl.player_in[3])
	var s := Vector2(-f.y, f.x) * (float(fl.player_in[6]) - 0.1)
	f *= float(fl.player_in[5]) - 0.1
	var me := PackedVector2Array([m + f + s, m + f - s, m - f - s, m - f + s])
	for c in traffic.cars:
		var ac := c as AICar
		if ac.world_pos().distance_squared_to(p.global_position) < 100.0 and not way_hits.has(ac.uid) and _hit(_corners(ac), me):
			way_hits[ac.uid] = [snappedf(t, 0.1), snappedf(ac.speed, 0.1), ac.world_pos().round()]
		var i := ac.slot
		if i >= 0 and i < fl.lane.size() and fl.mode[i] != TrafficFlow.FREE and fl.al_back[i] > 0.0:
			way_back[ac.uid] = true
			if net.l_de[fl.lane[i]] >= 0:
				var to := net.dir_at(fl.lane[i], fl.s[i])
				way_tilt = maxf(way_tilt, absf(rad_to_deg(wrapf(ac.heading - atan2(-to.x, -to.y), -PI, PI))))


var crash_at := -1.0
var crash_target: AICar
var crash_log_t := 0.0


func _crash_test(delta: float) -> void:
	## --crashai=<s>: nach s Sekunden fährt der Spieler mit 15 m/s auf ein KI-Auto (Physik-Interaktion prüfen)
	var p := traffic.player as RigidBody3D
	if crash_target == null and t >= crash_at:
		var best: AICar = null
		for c in traffic.cars:
			var ac := c as AICar
			if not ac.is_bus and ac.speed > 6.0:
				best = ac
				break
		if best == null:
			return
		crash_target = best
		# Spieler steht quer auf der Route 25 m voraus; das KI-Auto sieht ihn nicht (Seitenaufprall)
		var q := best._lookahead_point(25.0)
		var q2 := best._lookahead_point(27.0)
		var dirv := Vector2(q2.x - q.x, q2.z - q.z).normalized()
		var yaw := atan2(-dirv.x, -dirv.y) + PI * 0.5
		traffic.ignore_player = true
		p.freeze = false
		p.global_transform = Transform3D(Basis(Vector3.UP, yaw), Vector3(q.x, q.y + 0.5, q.z))
		p.linear_velocity = Vector3.ZERO
		p.angular_velocity = Vector3.ZERO
		(p as PlayerCar)._v_before = Vector3.ZERO
		print("CRASHTEST Start: Ziel #%d v=%.1f fährt auf den querstehenden Spieler" % [best.uid, best.speed])
	if crash_target != null and crash_log_t < 6.0:
		crash_log_t += delta
		if int(crash_log_t * 10.0) != int((crash_log_t - delta) * 10.0) and int(crash_log_t * 10.0) % 5 == 0:
			var tv := crash_target.velocity()
			var touching := []
			for bdy in p.get_colliding_bodies():
				touching.append("%s(%s)" % [bdy.name, bdy.get_parent().name if bdy.get_parent() else ""])
			print("   berührt: ", touching)
			print("CRASHTEST t+%.1f Spieler %s frozen=%s v=%.1f | Ziel #%d wrack=%s v=%.1f ω=%.2f Abstand %.1f" % [crash_log_t, str(p.global_position), str(p.freeze), p.linear_velocity.length(), crash_target.uid, str(crash_target.wrecked), tv.length(), crash_target.wreck.angular_velocity.y if crash_target.wreck else 0.0, p.global_position.distance_to(crash_target.world_pos())])


var _all_there := false
var _wait := 0.0


func _bench(delta: float) -> void:
	if traffic == null:
		return
	if not _all_there:
		# erst messen, wenn alle Kacheln im Umkreis stehen (ohne Fenster läuft die Simulation schneller als der Aufbau)
		var w := traffic.terrain as World
		if w != null and not w.all_loaded():
			return
		_all_there = true
		print("TRAFFICBENCH alle Kacheln geladen nach %.0f s" % (Time.get_ticks_msec() / 1000.0))
		_wait = 1.0
	if _wait > 0.0:
		# die Kachel reicht ihren Straßengraphen erst ein paar Bilder später herein
		_wait -= delta
		if _wait > 0.0:
			return
		if main.args.has("time"):
			main.env_mgr.set_time(float(main.args["time"]))   # die Uhr lief während des Aufbaus Stunden voraus
		Timetable.hours = main.env_mgr.hours
		traffic.flow.refill_next = true
		if not gaps.lines.is_empty():
			gaps.setup()
	t += delta
	frame += 1
	if crash_at >= 0.0:
		_crash_test(delta)
	phys_ms += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
	phys_n += 1
	var cars: Array = traffic.cars
	max_cars = maxi(max_cars, cars.size())
	for c in cars:
		var ac := c as AICar
		speed_sum += ac.speed
		speed_n += 1
		for m in ac.markers:
			if bool(m["entered"]) and m.has("enter_st"):
				var key := "%d-%d" % [ac.uid, int(m["node"])]
				if not entered_seen.has(key):
					entered_seen[key] = true
					var st := int(m["enter_st"])
					if st == SignalCtl.RED:
						red_runs += 1
						if red_runs <= 12:
							var ap: Array = m["app"]
							print("  Rot t=%.1f Auto#%d v %.1f bei (%.0f, %.0f) Knoten %d Haltelinie %.1f m, Gelb-Verz. %.1f, d_stop %.1f" % [t, ac.uid, ac.speed, ac.pos.x, ac.pos.z, int(m["node"]), float(ap[6]) if not ap.is_empty() else -1.0, ac.yellow_b, float(m.get("d_stop", 0.0))])
					elif st == SignalCtl.YELLOW:
						yellow_runs += 1
		if ac._limit == "junction" and ac.speed < 0.3:
			wait_long[ac.uid] = float(wait_long.get(ac.uid, 0.0)) + delta
			if float(wait_long[ac.uid]) > 40.0 and not deadlocks.has(ac.uid):
				deadlocks[ac.uid] = ac.world_pos()
		else:
			wait_long[ac.uid] = 0.0
		if ac is BusCar:
			var b := ac as BusCar
			if last_stop.get(ac.uid, b.next_stop) != b.next_stop:
				stops_served += 1
			last_stop[ac.uid] = b.next_stop
			if b.at_stop and not bus_at.get(ac.uid, false):
				bus_halts += 1
			bus_at[ac.uid] = b.at_stop
			if b.line < 0 and not bus_lost.has(ac.uid):
				bus_lost[ac.uid] = b.world_pos()
	gaps.feed(t)
	if frame % 6 == 0:
		_check_overlaps(cars)
		if way_at >= 0.0:
			_in_the_way()
		gaps.sample(t)
		metrics.sample(traffic, delta * 6.0)
		if t > 8.0:
			mw.sample(traffic.flow, delta * 6.0)
			if main.args.has("tunnelzahl"):
				if tubes == null:
					tubes = preload("res://scripts/dev/tunnel_verkehr.gd").new()
				tubes.sample(traffic, main.world, delta * 6.0)
		if jam != null and frame % 30 == 0:
			jam.sample(delta * 30.0)
		if walkers != null:
			walkers.sample(main.peds, delta * 6.0)
	_report_t += delta
	if _report_t > 30.0:
		_report_t = 0.0
		_report(false)
	if shot_dir != "" and bench_cam != null:
		_shot_t += delta
		if _shot_t >= shot_every:
			_shot_t = 0.0
			var img := main.get_viewport().get_texture().get_image()
			var fn := "%s/bench_%02d.png" % [shot_dir, _shot_n]
			img.save_png(fn)
			print("BENCHSHOT ", fn, " t=", t)
			_shot_n += 1
			if cams.size() > 1:
				_place_cam(_shot_n)
	# heavy.sh beendet jeden Lauf nach 420 s, auch mitten in der Messung. Vorher selbst abschließen, sonst fehlt das Ergebnis.
	if t >= duration or Time.get_ticks_msec() > WALL_MAX:
		_report(true)
		main.get_tree().quit()


func _check_overlaps(cars: Array) -> void:
	var P: Array = []
	for c in cars:
		P.append((c as AICar).world_pos())
	for i in cars.size():
		var a := cars[i] as AICar
		if a.ghost_t > 0.0 or a.wrecked:
			continue
		var pa: Vector3 = P[i]
		for j in range(i + 1, cars.size()):
			if pa.distance_squared_to(P[j]) > 400.0 or absf(pa.y - P[j].y) > 2.5:
				continue                                 # auch wer auf der Brücke über mir fährt, zählt nicht
			var b := cars[j] as AICar
			if b.ghost_t > 0.0 or b.wrecked:
				continue
			if _obb(a, b):
				var key := "%d-%d" % [mini(a.uid, b.uid), maxi(a.uid, b.uid)]
				if not pairs.has(key):
					pairs[key] = true
					overlaps.append([t, a.world_pos(), a.speed, b.speed, _desc(a), _desc(b), rad_to_deg(wrapf(b.heading - a.heading, -PI, PI)), _fluss(a), _fluss(b)])


## Querend und in Fahrt? Nur das sieht im Spiel aus, als führen zwei Wagen durcheinander hindurch
static func _crossing(o: Array) -> bool:
	return absf(o[6]) > 25.0 and absf(o[6]) < 155.0 and maxf(o[2], o[3]) > 0.5


## Was der Verkehrsfluss über den Wagen weiß: Bahn, Grund zum Bremsen, Reihenfolge in der Ampelanlage, gelöste Verklemmung
func _fluss(c: AICar) -> String:
	var fl := traffic.flow
	var i := c.slot
	if i < 0 or i >= fl.lane.size() or fl.mode[i] == TrafficFlow.FREE:
		return "nicht im Verkehrsfluss"
	var l := fl.lane[i]
	return "Bahn %d%s s %.1f von %.1f v %.1f Grund %d wegen Platz %d (ich %d), Anlage %d Nr %d halt %d, frei noch %.1f s%s" % [l, "k" if fl.net.l_de[l] < 0 else "s", fl.s[i], fl.net.len_[l], fl.v[i], fl.why[i], fl.w_on[i], i,
		fl.net.l_grp[fl.sig_l[i]] if fl.sig_l[i] >= 0 else -1, fl.adm[i], fl.g_hold[i], fl.free_t[i] - fl.time, ", schiebt sich vorbei" if fl.squeeze.has(i) else ""]


func _desc(c: AICar) -> String:
	var mk := ""
	if not c.markers.is_empty():
		var m: Dictionary = c.markers[0]
		var app: Array = m["app"]
		mk = "K%d %s mv%d ds%.1f pri%s ph%s" % [int(m["node"]), "drin" if bool(m["entered"]) else "vor", int(m["move"]), float(m["d_stop"]), str(app[3]) if not app.is_empty() else "-", str(app[5]) if not app.is_empty() else "-"]
	return "%s#%d e%d/%d lim=%s %s" % ["Bus" if c.is_bus else "Auto", c.uid, c.cur_edge, c.cur_dir, c._limit, mk]


func _corners(c: AICar) -> PackedVector2Array:
	var f := Vector2(-sin(c.heading), -cos(c.heading))
	var r := Vector2(-f.y, f.x)
	var wp := c.world_pos()
	var p := Vector2(wp.x, wp.z)
	var hw := c.width * 0.5 - 0.15
	var fe := c.front_ext - 0.2
	var re := c.rear_ext - 0.2
	return PackedVector2Array([p + f * fe + r * hw, p + f * fe - r * hw, p - f * re - r * hw, p - f * re + r * hw])


func _obb(a: AICar, b: AICar) -> bool:
	return _hit(_corners(a), _corners(b))


static func _hit(pa: PackedVector2Array, pb: PackedVector2Array) -> bool:
	for poly in [pa, pb]:
		for k in 4:
			var e: Vector2 = poly[(k + 1) % 4] - poly[k]
			var ax := Vector2(-e.y, e.x)
			var amin := INF
			var amax := -INF
			var bmin := INF
			var bmax := -INF
			for q in pa:
				var d := q.dot(ax)
				amin = minf(amin, d)
				amax = maxf(amax, d)
			for q in pb:
				var d := q.dot(ax)
				bmin = minf(bmin, d)
				bmax = maxf(bmax, d)
			if amax < bmin or bmax < amin:
				return false
	return true


func _report(final: bool) -> void:
	var avg := speed_sum / maxf(float(speed_n), 1.0) * 3.6
	var waiting := 0
	var buses := 0
	for c in traffic.cars:
		if (c as AICar).speed < 0.3:
			waiting += 1
		if (c as AICar).is_bus:
			buses += 1
	# Autobahn getrennt: Anzahl, Durchschnittstempo, Stehende (ein Stau ohne Anlass wäre ein Fehler der Fahr-KI)
	var mw_n := 0
	var mw_v := 0.0
	var mw_stop := 0
	var mw_min := INF
	for c in traffic.cars:
		var ac := c as AICar
		if ac.cur_edge >= 0 and ac.cur_edge < traffic.edges.size() and String(traffic.edges[ac.cur_edge]["cls"]) in ["motorway", "trunk", "motorway_link"]:
			mw_n += 1
			mw_v += ac.speed * 3.6
			mw_min = minf(mw_min, ac.speed * 3.6)
			if ac.speed < 0.3:
				mw_stop += 1
				if OS.has_environment("DRESDEN_MWDBG"):
					print("    steht: (%.0f, %.0f) Kante %d %s Grenze '%s' Versatz %.1f" % [ac.pos.x, ac.pos.z, ac.cur_edge,
						String(traffic.edges[ac.cur_edge]["cls"]), ac._limit, ac.lane_shift])
	if mw_n > 0:
		print("  Autobahn: %d Fahrzeuge, Ø %.0f km/h, langsamstes %.0f km/h, stehend %d" % [mw_n, mw_v / float(mw_n), mw_min, mw_stop])
	print("  FPS %d, Bild %.1f ms, Prozess %.1f ms" % [Engine.get_frames_per_second(), 1000.0 / maxf(Engine.get_frames_per_second(), 1.0), Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0])
	print("  Physik-Rechenzeit Ø %.2f ms/Schritt, davon KI-Fahrzeuge %.2f ms (Denken %.2f ms), Prüfstand %.2f ms" % [phys_ms / maxf(float(phys_n), 1.0), AICar.prof_us / 1000.0 / maxf(float(phys_n), 1.0), AICar.prof_think_us / 1000.0 / maxf(float(phys_n), 1.0), own_us / 1000.0 / maxf(float(phys_n), 1.0)])
	own_us = 0
	AICar.prof_us = 0
	AICar.prof_think_us = 0
	var mk := 0
	var rs := 0
	for c in traffic.cars:
		mk += (c as AICar).markers.size()
		rs += (c as AICar).route.size()
	var fl := traffic.flow
	var steps := maxf(float(traffic.prof_steps), 1.0)
	print("  Verkehrsfluss: %d Fahrzeuge im Umkreis, davon %d als AICar · Hauptthread %.2f ms je Bild · Hintergrund %.2f ms je Schritt (%d Schritte) · Zählwerk %s" % [
		fl.n_flow, traffic.cars.size(), traffic.prof_main / 1000.0 / maxf(float(phys_n), 1.0), traffic.prof_flow / 1000.0 / steps, traffic.prof_steps, str(fl.st)])
	var need := 0.0
	for q in fl.cls_len_need:
		need += q
	print("  Gassen: %d Wagen mit Erlaubnis, zurückgesetzt %d, umgekehrt %d, anders weiter %d, ohne Erlaubnis %d" % [fl.alleys.by.size(), int(fl.st.get("al_zurueck", 0)), int(fl.st.get("al_heraus", 0)), int(fl.st.get("al_umweg", 0)), int(fl.st.get("al_wild", 0))])
	if way_on >= 0.0:
		print("  IMWEG seit %.0f s: Spieler berührt von %d Wagen %s, nahe Wagen beim Zurücksetzen %d, größte Schräglage %.0f Grad" % [t - way_on, way_hits.size(), str(way_hits), way_back.size(), way_tilt])
	print("  Nachfrage: %.2f Uhr, Stufe %.2f, Soll %.0f Fahrzeuge auf %d Kanten im Umkreis %.0f m um %s" % [fl.hour, fl.level, need, fl.act.size(), fl.radius, str(fl.center)])
	red_runs = int(fl.st["red"])                  # Ampeln überwacht der Verkehrsfluss für alle Fahrzeuge
	traffic.prof_main = 0
	traffic.prof_flow = 0
	traffic.prof_steps = 0
	var parts := ""
	for k in AICar.prof_parts:
		parts += " %s %.2f" % [k, AICar.prof_parts[k] / 1000.0 / maxf(float(phys_n), 1.0)]
	AICar.prof_parts.clear()
	print("  Teile:%s | Marken %d Routenpunkte %d Knoten %d Kanten %d" % [parts, mk, rs, traffic.nodes.size(), traffic.edges.size()])
	phys_ms = 0.0
	phys_n = 0
	print("TRAFFICBENCH t=%.0f s Fahrzeuge %d (Busse %d, max %d) Ø %.1f km/h stehend %d | Überschneidungen %d | Rot %d Gelb %d | Patt>40s %d | Halte %d angefahren/%d weiter, Linie verloren %d | %s" % [
		t, traffic.cars.size(), buses, max_cars, avg, waiting, overlaps.size(), red_runs, yellow_runs, deadlocks.size(), bus_halts, stops_served, bus_lost.size(), str(traffic.stats)])
	for c in traffic.cars:
		if c is BusCar:
			var b := c as BusCar
			var ns := "-"
			if b.line >= 0 and b.next_stop < b.stops.size():
				ns = "%s in %.0f m" % [String(b.stops[b.next_stop][3]), float(b.stops[b.next_stop][0]) - b.line_s - b.length * 0.5]
			print("  Bus %s uid %d v %.1f s %.0f halt %s nächster %s grenze %s" % [traffic.bus_routes[b.line]["ref"] if b.line >= 0 else "?", b.uid, b.speed, b.line_s, str(b.at_stop), ns, b._limit])
	var tr: Trams = traffic.trams
	if tr:
		var pf := [0, 0, 0]
		var nst := 0
		for w in tr.ways:
			pf[int(w.get("pref", 0)) + 1] += 1
			nst += (w.get("stops", []) as Array).size()
		var ok := 0
		var bad := 0
		var free := 0
		var dw := 0
		for u in tr.trams:
			var tu := u as TramUnit
			if tu.dead:
				continue
			var pr: int = tr.ways[tu.way].get("pref", 0)
			if pr == 0:
				free += 1
			elif pr == tu.dir:
				ok += 1
			else:
				bad += 1
			if tu.dwell > 0.0:
				dw += 1
		var on_line := 0
		var lines := []
		for u in tr.trams:
			var tu := u as TramUnit
			if tu.dead or tu.route < 0:
				continue
			var hp := tr.way_point(tu.way, tu.s)
			var pr2 := tr.route_project(tu.route, Vector2(hp.x, hp.z), tu.route_s - 20.0, tu.route_s + 40.0)
			if float(pr2[1]) < 6.0:
				on_line += 1
			lines.append("%s→%s (%.0f m)" % [tr.routes[tu.route]["ref"], tr.routes[tu.route]["to"], float(pr2[1])])
		print("  Straßenbahn: Gleise mit Richtung +%d/−%d, ohne %d · Haltepunkte %d · Bahnen richtig %d, falsch %d, frei %d, halten %d" % [pf[2], pf[0], pf[1], nst, ok, bad, free, dw])
		print("  Bahnlinien: %d von %d auf ihrer Linie · %s" % [on_line, tr.trams.size(), ", ".join(lines)])
	metrics.report()
	if final:
		mw.report()
		if tubes != null:
			tubes.result()
	if walkers != null:
		walkers.report()
	if final:
		gaps.report()
	if final and jam != null:
		jam.report()
		print(jam.verdict(duration, overlaps.filter(_crossing).size()))
		var lets: Array = traffic.flow.let_list()
		print("  Nach %.0f s Warten auf Vorfahrt durchgelassen: %d Fahrzeuge an %d Einmündungen, häufigste [Zahl, x, z]: %s" % [TrafficFlow.EAGER_T, lets.reduce(func(n: int, q: Array) -> int: return n + int(q[0]), 0), lets.size(), str(lets.slice(0, 6))])
	if final:
		for o in overlaps.slice(0, 20):
			print("  Überschneidung t=%.1f bei %s (v %.1f / %.1f, Δψ %.0f°)\n      A: %s\n         %s\n      B: %s\n         %s" % [o[0], str(o[1]), o[2], o[3], o[6], o[4], o[7], o[5], o[8]])
		for k in deadlocks.keys().slice(0, 8):
			print("  Patt bei ", deadlocks[k])
