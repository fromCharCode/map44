extends RefCounted
## Prüflauf Hindernis auf der Autobahn, Zusatz zum Verkehrsprüfstand:
##   --stehen=<Läufe>    der Spielerwagen erscheint auf dem rechten Fahrstreifen und steht dort 60 s
##   --notbremsung=<Läufe>  er fährt mit bis zu 200 km/h auf der linken Spur und bremst dann voll ab
##   --person=1          statt des Wagens steht eine Person auf dem Streifen
## Gezählt wird jede Berührung mit dem Umriss des Wagens (Vergleich der Rechtecke, ohne Physik) und wer aufeinander auffährt.

const STAND := 60.0
const PAUSE := 14.0
const VOLL := 9.0                # Vollbremsung des Spielers (m/s²)

var traffic: Traffic
var runs := 3
var brake := false
var person := false
var n := 0
var phase := 0                   # 0 Pause, 1 fährt, 2 steht
var since := 0.0
var home := Vector3.ZERO
var lane := -1
var at_s := 0.0
var v := 0.0
var dir := Vector2(0, -1)
var hits := {}                   # Fahrzeug -> Beschreibung
var rear := {}                   # Paar -> Beschreibung
var all_hits := 0
var all_rear := 0
var hard := 0.0
var hard_near := 0.0
var passed := {}
var queue := 0
var behind := {}
var log_: Array = []


func setup(t: Traffic, args: Dictionary) -> void:
	traffic = t
	brake = args.has("notbremsung")
	person = args.has("person")
	runs = int(args["notbremsung"] if brake else args["stehen"])
	home = (t.player as Node3D).global_position
	if person:
		# Peds leert die Liste der Personen auf der Fahrbahn alle 0,1 s. Diese hier muss danach und vor dem Verkehr hinein
		var main: Node = t.get_parent()
		if main.get("peds") != null:
			(main.get("peds") as Node).process_priority = -20


func _find(shift: float) -> bool:
	var net := traffic.flow.net
	var best := 420.0
	lane = -1
	for de in net.de_lane.size():
		var l := net.de_lane[de]
		if l < 0 or net.l_mw[l] != 1 or net.len_[l] < 30.0:
			continue
		if brake:
			l += net.de_n[de] - 1
		else:
			while net.l_left[l] >= 0 and net.l_end[l] == 1:
				l = net.l_left[l]
		var q := net.project(l, home.x, home.z)
		var d := Vector2(net.at(l, q.x).x - home.x, net.at(l, q.x).z - home.z).length()
		if d < best:
			best = d
			lane = l
			at_s = q.x
	if lane < 0:
		return false
	_ahead(shift)
	return true


func _ahead(d: float) -> void:
	var net := traffic.flow.net
	at_s += d
	while at_s > net.len_[lane]:
		var c := net.fwd(lane) if net.l_de[lane] >= 0 else net.c_to[lane]
		if c < 0:
			at_s = net.len_[lane]
			return
		at_s -= net.len_[lane]
		lane = c


func _pose(v_: float) -> void:
	var net := traffic.flow.net
	var p := traffic.player as RigidBody3D
	var a := net.at(lane, at_s)
	dir = net.dir_at(lane, at_s)
	v = v_
	p.global_transform = Transform3D(Basis(Vector3.UP, atan2(-dir.x, -dir.y)), a + Vector3(0, 0.5, 0))
	p.linear_velocity = Vector3(dir.x, 0, dir.y) * v
	if traffic.cam:
		traffic.cam.global_transform = Transform3D(p.global_basis, a + Vector3(-dir.x * 7.0, 3.0, -dir.y * 7.0))


func step(dt: float) -> bool:
	## wahr = fertig
	since += dt
	var f := traffic.flow
	match phase:
		0:
			if since < (4.0 if n == 0 else PAUSE):
				return false
			if n >= runs or not _find(float(n) * 130.0):
				return true
			n += 1
			since = 0.0
			hits.clear()
			rear.clear()
			passed.clear()
			behind.clear()
			hard = 0.0
			hard_near = 0.0
			queue = 0
			phase = 1 if brake else 2
			if person:
				f.fresh = true                           # wie beim Versetzen: Niemand ist schon so nah, dass er nicht mehr halten kann
				traffic._solid_t = 0.0
				return false
			traffic.ignore_player = false
			_pose(33.0 if brake else 0.0)
			print("STAND Lauf %d: %s bei (%.0f, %.0f), Streifen %d/%d" % [n, "fährt los" if brake else "steht", traffic.player.global_position.x, traffic.player.global_position.z, f.net.l_k[lane] + 1 if f.net.l_de[lane] >= 0 else -1, f.net.de_n[f.net.l_de[lane]] if f.net.l_de[lane] >= 0 else -1])
			return false
		1:
			# mitfahren, dann nach 14 s voll bremsen
			var vt := 200.0 / 3.6
			if since < 14.0:
				var j := f.ahead[f.pl] if f.pl >= 0 else -1
				var g := f.s[j] - f.ln[j] - f.s[f.pl] if j >= 0 else INF
				v = clampf(v + minf(TrafficFlow._idm(v, g, f.v[j], 0.9, 3.0, 2.5, 3.0) if j >= 0 else 2.5, (vt - v) * 0.8) * dt, 0.0, vt)
			else:
				if log_.size() < n:
					log_.append(v * 3.6)
				v = maxf(v - VOLL * dt, 0.0)
				if v <= 0.0:
					phase = 2
					since = STAND - 25.0
			_ahead(v * dt)
			_pose(v)
		2:
			if not person:
				_pose(0.0)
			if since >= STAND:
				_close()
				phase = 0
				since = 0.0
				var p := traffic.player as RigidBody3D
				traffic.ignore_player = true
				p.linear_velocity = Vector3.ZERO
				p.global_position = home
				return false
	_count(dt)
	return false


func _info(o: Array) -> String:
	var f := traffic.flow
	var i: int = o[9]
	if i < 0:
		return "?"
	var c: AICar = null
	for q in traffic.cars:
		if (q as AICar).slot == i:
			c = q
	return ("Verb. " if f.net.l_de[f.lane[i]] < 0 else ("Rampe " if f.net.l_mw[f.lane[i]] == 2 else "")) + "%.0f/%.0f m " % [f.s[i], f.net.len_[f.lane[i]]] + "[Bahn %d Str. %d lat %.1f->%.1f lc %d why %d a %.1f vor %s%s]" % [f.lane[i], f.net.l_k[f.lane[i]] + 1, f.lat[i], f.lat_to[i], f.lc_d[i], f.why[i], f.acc[i], str(f.ahead[i]), " nah: shift %.1f gap %.1f by %d" % [c.lane_shift, c._lead_gap, c._tail_by] if c != null else ""]


func _person() -> void:
	if phase != 2:
		return
	var a := traffic.flow.net.at(lane, at_s)
	dir = traffic.flow.net.dir_at(lane, at_s)
	if not Peds.on_road_pts.has(a):
		Peds.on_road_pts.append(a)


func _box(p: Vector2, d: Vector2, hl: float, hw: float) -> PackedVector2Array:
	var s := Vector2(-d.y, d.x) * hw
	d *= hl
	return PackedVector2Array([p + d + s, p + d - s, p - d - s, p - d + s])


func _count(_dt: float) -> void:
	if Engine.get_physics_frames() % 3 != 0 or since < 0.3 and phase == 2 and not brake:
		return                                    # beim Versetzen räumt der Verkehr die Stelle erst im nächsten Rechenschritt
	var f := traffic.flow
	var a := f.net.at(lane, at_s)
	var me := _box(Vector2(a.x, a.z), dir, 0.3 if person else 2.3, 0.3 if person else 0.9)
	var near: Array = []
	for i in f.hi:
		if f.mode[i] != TrafficFlow.FLOW:
			continue
		var x := f.axles(i)
		var m: Vector3 = (x[0] + x[1]) * 0.5
		if f.knd[i] >= TrafficFlow.TRUCK and f.models[f.model[i]].size() > 7:
			# Lkw: Die Mitte zwischen den Achsen ist nicht die Mitte des Fahrzeugs
			m = x[0] + (x[0] - x[1]).normalized() * (float(f.models[f.model[i]][7]["f"]) - f.ln[i] * 0.5)
		if m.distance_squared_to(a) > 160000.0:
			continue
		var d := Vector2(x[0].x - x[1].x, x[0].z - x[1].z).normalized()
		near.append([i, Vector2(m.x, m.z), d, f.ln[i], f.wd[i], f.v[i], "fern", f.acc[i], m.y, i])
	for c in traffic.cars:
		var ac := c as AICar
		var w := ac.world_pos()
		if w.distance_squared_to(a) > 160000.0:
			continue
		var h := ac.heading
		if not ac.wrecked:
			w += Vector3(-sin(h), 0, -cos(h)) * (ac.front_ext - ac.rear_ext) * 0.5
		if ac.wrecked and ac.wreck != null and is_instance_valid(ac.wreck):
			var bz := ac.wreck.global_basis.z
			h = atan2(bz.x, bz.z)
		near.append([100000 + ac.uid, Vector2(w.x, w.z), Vector2(-sin(h), -cos(h)), ac.length, ac.width, ac.velocity().length(), "Wrack" if ac.wrecked else "nah", ac.accel_now if "accel_now" in ac else 0.0, w.y, ac.slot])
	var boxes: Array = []
	var q := 0
	for o in near:
		var b := _box(o[1], o[2], float(o[3]) * 0.5 - 0.05, float(o[4]) * 0.5 - 0.05)
		boxes.append(b)
		var r: Vector2 = o[1] - Vector2(a.x, a.z)
		if absf(float(o[8]) - a.y) > 3.0:
			continue
		var al := r.dot(dir)
		if o[2].dot(dir) > 0.8 and absf(r.dot(Vector2(-dir.y, dir.x))) < 14.0:
			if al < 0.0:
				behind[o[0]] = true
				if float(o[5]) < 1.0 and al > -250.0:
					q += 1
			elif behind.has(o[0]):
				passed[o[0]] = true
		if r.length_squared() < 200.0 and not hits.has(o[0]) and not Geometry2D.intersect_polygons(b, me).is_empty():
			var i: int = o[9]
			hits[o[0]] = "t+%.1f s %s, %.0f km/h, Streifen %d, Grund %d, Alter %.0f s, quer %.1f m, eigenes Tempo %.0f" % [since, o[6], float(o[5]) * 3.6, f.net.l_k[f.lane[i]] if i >= 0 else -1, f.why[i] if i >= 0 else -1, f.time - f.born[i] if i >= 0 else -1.0, r.dot(Vector2(-dir.y, dir.x)), v * 3.6]
	queue = maxi(queue, q)
	for i in near.size():
		for j in range(i + 1, near.size()):
			var o: Array = near[i]
			var p: Array = near[j]
			if (o[1] as Vector2).distance_squared_to(p[1]) > 250.0 or absf(float(o[8]) - float(p[8])) > 2.5:
				continue
			var key := "%d-%d" % [mini(o[0], p[0]), maxi(o[0], p[0])]
			if not rear.has(key) and not Geometry2D.intersect_polygons(boxes[i], boxes[j]).is_empty():
				rear[key] = "t+%.1f s %s/%s %.0f und %.0f km/h, %.0f m vom Wagen" % [since, o[6], p[6], float(o[5]) * 3.6, float(p[5]) * 3.6, ((o[1] as Vector2) - Vector2(a.x, a.z)).dot(dir)] + " längs %.1f quer %.1f, %s%d | %s%d" % [((p[1] as Vector2) - (o[1] as Vector2)).dot(o[2]), ((p[1] as Vector2) - (o[1] as Vector2)).dot(Vector2(-o[2].y, o[2].x)), _info(o), o[9], _info(p), p[9]]


func _close() -> void:
	all_hits += hits.size()
	all_rear += rear.size()
	print("STAND Lauf %d: %d Aufprälle, %d Überschneidungen untereinander, vorbeigefahren %d, längste Schlange %d%s" % [n, hits.size(), rear.size(), passed.size(), queue, ", gebremst aus %.0f km/h" % log_[n - 1] if brake and log_.size() >= n else ""])
	for k in hits:
		print("    Aufprall ", hits[k])
	for k in rear.keys().slice(0, 6):
		print("    untereinander ", rear[k])


func result() -> void:
	print("STAND gesamt: %d Läufe, %d Aufprälle, %d Überschneidungen untereinander" % [n, all_hits, all_rear])
