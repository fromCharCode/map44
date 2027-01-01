class_name TramUnit
extends Node3D
## Eine Straßenbahn: Kopfposition auf dem Gleisgraph, Wagenabschnitte folgen der gefahrenen Spur.

var system: Trams
var way := 0
var dir := 1                   # +1: Richtung Gleisende, -1: Richtung Gleisanfang
var s := 0.0                   # Position des Kopfes entlang des Gleises
var speed := 0.0
var v_cruise := 11.0
var dist := 0.0                # gesamte zurückgelegte Strecke
var trail: Array = []          # [dist, Vector3]
var offsets: Array[float] = []
var bodies: Array = []         # AnimatableBody3D je Abschnitt
var dead := false
var dwell := 0.0
var next_dwell_at := 0.0
var doors: TramDoors
var mitfahrt := false          # der Spieler fährt mit (mitfahrt.gd)
var _at_stop := false          # hält an einer echten Haltestelle, nur dort gehen die Türen auf
var _last_dir := Vector2(0, -1)
var sec_half: Array[float] = []   # halbe Wagenkastenlänge je Abschnitt
var sec_bogies: Array = []        # je Abschnitt: lokale z der Drehgestellmitten (vorn = kleineres z)
var labels: Array = []
var route := -1                # Index in system.routes (echte Linie) oder -1
var route_s := 0.0             # Bogenlänge des Kopfes auf der Linie
var _route_t := 0.0
var head_pos := Vector3.ZERO
var bell := 0                  # zählt hoch, wenn der Fahrer klingelt (Anfahrt an der Haltestelle, Hindernis auf dem Gleis)
var _look_t := 0.0


## Einmal klingeln? WorldAudio fragt nach und spielt den Ton, sobald die Bahn rollt.
func take_bell() -> bool:
	if bell == 0 or speed < 2.0:
		return false
	bell = 0
	return true


var _free := INF               # so weit ist der Weg frei: rote Ampel oder Bahn davor
var _wait_t := 0.0
var _push_t := 0.0             # so lange wird die andere Bahn nicht beachtet (Patt gelöst)
var island := -1.0             # Abstand der Insel an der jetzigen Haltestelle (Traffic), -1 = noch nicht bestimmt
var _car_at := INF             # Streckenstand am Heck des nächsten Fahrzeugs auf dem Gleis (aus TrafficFlow) und dessen Tempo
var _car_v := 0.0
var _car_x := false            # es steht quer
var _car_t := 0.0              # Alter dieser Meldung
var _car_wait := 0.0           # so lange steht die Bahn schon dahinter
var stands := 0.0              # so lange steht sie schon abseits einer Haltestelle (Prüfstand)
var _hit_at := INF             # dasselbe für Spieler, Wracks und Einsatzwagen
var _hit_v := 0.0
var _hit_t := 0.0
var _hit_q := false            # der Spieler wartet selbst in einer Schlange


## Nächstes Fahrzeug auf dem Gleis voraus: [Streckenstand an seinem Heck, Tempo, steht quer] oder leer
func sees(r: Array) -> void:
	_car_at = float(r[0]) if not r.is_empty() else INF
	_car_v = float(r[1]) if not r.is_empty() else 0.0
	_car_x = not r.is_empty() and bool(r[2])
	_car_t = 0.0


## Wartet sie auf Querverkehr, der noch auf dem Gleis steht?
func waits_cross() -> bool:
	return _car_x and speed < 0.5 and dwell <= 0.0 and _car_at - dist < 6.0


## Steigen gerade Fahrgäste ein und aus?
func boarding() -> bool:
	return _at_stop and dwell > 1.0 and speed < 0.3


## Höchstes Tempo hinter einem Fahrzeug mit Tempo u, dessen Heck gap Meter vor der Front ist: Betriebsbremsung bis 2,5 m Abstand
static func follow(gap: float, u: float) -> float:
	return sqrt(maxf(u * u + 2.4 * (gap - 2.5 - u), 0.0))


## Fünfmal je Sekunde vorausschauen. Bahnen halten an der Haltelinie der Fahrspuren neben ihrem Gleis und fahren mit deren Phase.
func _look_ahead() -> void:
	_free = INF
	var tr := system.traffic
	var by_tram := false
	var pts := system.path_ahead(self, clampf(speed * speed / 2.0 + 25.0, 40.0, 110.0), 4.0)
	for k in pts.size():
		var f: Array = pts[k]
		var at := Vector2(f[0], f[1])
		var d := Vector2(f[2], f[3])
		var gone := float(k + 1) * 4.0
		if tr != null:
			for sg in tr.signals_at(at):
				var rel: Vector2 = sg[0] - at
				var along := rel.dot(d)
				# An großen Plätzen liegen die Gleise bis zu 18 m neben der Haltelinie, dann muss die Richtung genau stimmen
				var same: float = d.dot(sg[1])
				if absf(along) > 2.0 or same < 0.85 or absf(rel.cross(d)) > (20.0 if same > 0.95 else 14.0):
					continue
				var ds := gone + along - 1.0
				var st := SignalCtl.state(sg[3], sg[2])
				if ds < 0.3 or st == SignalCtl.GREEN or (st == SignalCtl.YELLOW and speed * speed / 2.6 > ds):
					continue
				_free = minf(_free, ds)
		if _push_t <= 0.0:
			for o in system.trams:
				var u := o as TramUnit
				if u == self or u.head_pos.distance_squared_to(head_pos) > 28000.0:
					continue
				for i in u.bodies.size():
					var q := (u.bodies[i] as Node3D).global_position
					var rel := Vector2(q.x, q.z) - at
					if absf(rel.dot(d)) < 2.1 and absf(rel.cross(d)) < 2.2:
						_free = minf(_free, maxf(gone + rel.dot(d) - u.sec_half[i] - 3.0, 0.0))
						by_tram = true
		if _free < INF:
			break
	_look_solids(pts)
	# Zwei Bahnen, die sich an einer Kreuzung gegenseitig im Weg stehen: eine fährt nach einer halben Minute weiter
	_wait_t = _wait_t + 0.2 if by_tram and speed < 0.1 and dwell <= 0.0 else 0.0
	if _wait_t > 25.0 + float(system.trams.find(self)):
		_wait_t = 0.0
		_push_t = 10.0


func setup(sys: Trams, scene: String, multi: bool, offs: Array[float], wi: int, d: int, start_s: float) -> void:
	system = sys
	way = wi
	dir = d
	s = start_s
	offsets = offs
	next_dwell_at = dist + system.rng.randf_range(120.0, 320.0)
	var ps := load(scene) as PackedScene
	var root := ps.instantiate() as Node3D
	var secs: Array[Node3D] = []
	if multi:
		for i in offs.size():
			var n := root.find_child("Section_%d" % i, true, false) as Node3D
			if n:
				secs.append(n)
	else:
		secs.append(root)
	for i in secs.size():
		var sec := secs[i]
		var body := AnimatableBody3D.new()
		body.sync_to_physics = true
		body.collision_layer = 4
		body.collision_mask = 0
		if sec.get_parent():
			sec.get_parent().remove_child(sec)
		sec.owner = null
		body.add_child(sec)
		sec.position = Vector3.ZERO if multi else sec.position
		# Abschnittsdaten aus dem Modell: Länge (Wagenkasten-Mesh "Body_*"), Drehgestelle (Leerknoten "Bogie_*")
		var half := 44.5 / secs.size() * 0.5
		var bz: Array = []
		for ch in sec.get_children():
			var nm := String(ch.name)
			if nm.begins_with("Body") and ch is MeshInstance3D:
				var bb: AABB = (ch as MeshInstance3D).get_aabb()
				half = bb.size.z * 0.5
			elif nm.begins_with("Bogie") and ch is Node3D:
				bz.append((ch as Node3D).position.z)
		bz.sort()
		sec_half.append(half)
		sec_bogies.append(bz)
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(2.5, 3.2, half * 2.0 - 0.15)
		cs.shape = bs
		cs.position = Vector3(0, 1.9, 0)
		body.add_child(cs)
		add_child(body)
		bodies.append(body)
		_fix_materials(sec)
		CarModel.gi_receive(sec)
	if multi:
		root.queue_free()
	_make_displays()
	doors = TramDoors.new(bodies)
	# Anfangsspur: rückwärts entlang des Gleises auffüllen
	var d0 := system.way_dir(way, s, dir)
	_last_dir = d0
	var p0 := system.way_point(way, s)
	var back := 0.0
	trail.clear()
	while back <= 60.0:
		var q := Vector3(p0.x - d0.x * back, p0.y, p0.z - d0.y * back)
		trail.push_front([-back, q])
		back += 1.0
	dist = 0.0
	_update_bodies()


static var _glass: ShaderMaterial        # Seitenscheiben (main.gd leert dieses Feld beim Beenden)


static func _window(windshield: bool) -> ShaderMaterial:
	## Scheiben mit scheinbarem Innenraum (tram_window.gdshader); Front- und Heckscheibe dunkler
	if _glass == null:
		_glass = ShaderMaterial.new()
		_glass.shader = load("res://shaders/tram_window.gdshader")
	if not windshield:
		return _glass
	if not CarModel._ai_light.has("tram_front"):
		var m := _glass.duplicate() as ShaderMaterial
		m.set_shader_parameter("windshield", 1.0)
		m.set_shader_parameter("lit", 0.35)
		CarModel._ai_light["tram_front"] = m
	return CarModel._ai_light["tram_front"]


func _fix_materials(n: Node) -> void:
	var stack: Array = [n]
	while not stack.is_empty():
		var x: Node = stack.pop_back()
		for c in x.get_children():
			stack.append(c)
		if x is MeshInstance3D:
			var mi := x as MeshInstance3D
			if String(mi.name).begins_with("Lamps"):
				mi.lod_bias = 40.0               # winzige Dreiecke: die Netzvereinfachung ließ sie schon aus 10 m verschwinden
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif String(mi.name).begins_with("Detail"):
				# Den Schatten wirft der Wagenkasten. Anbauteile und Scheiben kosteten je Zug über hundert Zeichenaufrufe.
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for i in mi.mesh.get_surface_count():
				var m := mi.mesh.surface_get_material(i)
				if m == null:
					continue
				var nm := String(m.resource_name)
				match nm:
					"TramPaint":
						mi.set_surface_override_material(i, _paint(m as StandardMaterial3D))
					"TramWindow", "Glass":
						mi.set_surface_override_material(i, _window(false))
					"TramWindscreen":
						mi.set_surface_override_material(i, _window(true))
					"LcdEmit":
						var lm := m as StandardMaterial3D
						lm.emission_enabled = true
						lm.emission = Color(0.55, 0.8, 0.42)
						lm.emission_energy_multiplier = 0.5
					"LampWell", "LampOff", "HeadlightEmit", "DaylightEmit", "TaillightEmit", "TailOff", "Blinker":
						# gleiche Leuchten wie Busse und Pkw; Bahnen fahren auch am Tag mit Licht
						mi.set_surface_override_material(i, _lamp(nm))
						mi.set_instance_shader_parameter("lights_on", 1.0)
						mi.set_instance_shader_parameter("run_on", 1.0)
					_:
						var pm := CarModel.part_material(m)
						if pm != null:
							mi.set_surface_override_material(i, pm)


static func _lamp(nm: String) -> ShaderMaterial:
	match nm:
		"LampOff":
			if not CarModel._ai_light.has("lamp_off"):
				var m := CarModel._light_mat(7).duplicate() as ShaderMaterial
				m.set_shader_parameter("dark", 1.0)
				CarModel._ai_light["lamp_off"] = m
			return CarModel._ai_light["lamp_off"]
		"TailOff":
			return CarModel._light_mat(3)
		"Blinker":
			return CarModel._light_mat(1)
	return CarModel._light_mat(CarModel.LAMP_KIND[nm])


static func _paint(src: StandardMaterial3D) -> ShaderMaterial:
	if not CarModel._ai_paint.has("tram"):
		CarModel._ai_paint["tram"] = CarModel.paint_material(src.albedo_color * Color(0.83, 0.80, 1.0) + Color(0.0, 0.0, 0.06, 0.0), 0.0, false)      # voller Gelbton überstrahlt in der Sonne
	return CarModel._ai_paint["tram"]


func _physics_process(delta: float) -> void:
	if dead:
		return
	var w: Dictionary = system.ways[way]
	var L: float = w["len"]
	# Geschwindigkeit: Kurven abbremsen, gelegentlich halten
	var ahead := system.way_dir(way, clampf(s + 18.0 * dir, 0.0, L), dir)
	var here := system.way_dir(way, s, dir)
	var turn := absf(here.angle_to(ahead))
	var vt := lerpf(v_cruise, 4.0, clampf(turn / 0.5, 0.0, 1.0))
	var stops: Array = w.get("stops", [])
	_look_t -= delta
	_push_t -= delta
	if _look_t <= 0.0:
		_look_t = 0.2
		_look_ahead()
	if _free < INF:
		vt = minf(vt, sqrt(2.0 * 1.2 * maxf(_free - 0.3, 0.0)))
	if dwell > 0.0:
		dwell = doors.hold(dwell - delta)         # mit offener Tür fährt keine Bahn an
		if dwell <= 0.0:
			island = -1.0
			if _free > 5.0:
				bell += 1
		vt = 0.0
	elif not stops.is_empty():
		# echte Haltestelle voraus: Front hält ~3 m hinter dem Mast (vordere Tür am Mast)
		var ds := _stop_ahead(stops, L)
		if ds < 200.0:
			vt = minf(vt, sqrt(2.0 * 1.0 * maxf(ds - 0.3, 0.0)))
			if ds < 0.8 and speed < 0.4:
				dwell = system.rng.randf_range(12.0, 22.0)
				_at_stop = true
				_served = "%d:%d" % [way, int(_stop_s)]
	elif dist > next_dwell_at:
		# keine Haltestellendaten: gelegentlich halten
		dwell = system.rng.randf_range(6.0, 12.0)
		_at_stop = false
		next_dwell_at = dist + system.rng.randf_range(300.0, 600.0)
	head_pos = system.way_point(way, s)
	# Fahrzeug voraus auf dem Gleis: mit Abstand folgen, vor einem stehenden anhalten
	_car_t += delta
	_hit_t += delta
	var g_car := _car_at + _car_v * _car_t - dist
	var g_hit := _hit_at + _hit_v * _hit_t - dist
	if _push_t <= 0.0 and g_car < 90.0:
		vt = minf(vt, follow(g_car, _car_v))
	if g_hit < 90.0:
		vt = minf(vt, follow(g_hit, _hit_v))
	# Klingeln nur, wenn jemand im Weg steht, nicht hinter einer Schlange vor der Ampel
	_bell_t -= delta
	if _bell_t <= 0.0 and speed > 2.0 and ((g_hit < 28.0 and _hit_v < 1.5 and not _hit_q) or (g_car < 28.0 and _car_x)):
		_bell_t = system.rng.randf_range(4.0, 8.0)
		bell += 1
	# Klemmt es vor der Bahn und sieht niemand hin, fährt sie nach einer Minute weiter, sonst steht die ganze Linie
	stands = stands + delta if speed < 0.1 and dwell <= 0.0 else 0.0
	_car_wait = _car_wait + delta if speed < 0.1 and dwell <= 0.0 and g_car < 4.0 else 0.0
	if _car_wait > 60.0 and system.traffic != null and system.traffic.flow.hidden(head_pos.x, head_pos.z):
		_car_wait = 0.0
		_push_t = 10.0
	if vt > speed:
		speed = minf(speed + 1.1 * delta, vt)
	else:
		# Reicht die Betriebsbremsung nicht mehr, hilft die Schienenbremse
		var hard := speed * speed > 4.4 * maxf(minf(g_car, g_hit) - 1.0, 0.1)
		speed = maxf(speed - (3.0 if hard else 2.2) * delta, vt)
	var step := speed * delta
	if _free < INF:
		_free -= step
	s += dir * step
	dist += step
	# Gleisende erreicht -> Folgegleis suchen
	if s >= L or s <= 0.0:
		var end := 1 if s >= L else 0
		var nxt := system.next_way(way, end, here, route, route_s)
		if nxt.is_empty():
			dead = true
			return
		way = nxt[0]
		var start_end: int = nxt[1]
		if start_end == 0:
			s = 0.3
			dir = 1
		else:
			s = system.ways[way]["len"] - 0.3
			dir = -1
	var p := system.way_point(way, s)
	if route >= 0:
		_route_t -= delta
		if _route_t <= 0.0:
			_route_t = 0.3
			var pr := system.route_project(route, Vector2(p.x, p.z), route_s - 10.0, route_s + 40.0)
			if float(pr[1]) < 8.0:
				route_s = float(pr[0])
			var rl: PackedFloat32Array = system.routes[route]["cum"]
			if route_s > rl[rl.size() - 1] - 30.0:
				_turn_route(Vector2(p.x, p.z), here)
	var last: Array = trail[trail.size() - 1]
	if Vector2(p.x - last[1].x, p.z - last[1].z).length() >= 0.8:
		trail.append([dist, p])
		while trail.size() > 140:
			trail.pop_front()
	doors.step(delta, dwell if _at_stop else 0.0)
	# Im Stand bleibt die Lage gleich. Zwei Schritte lang noch setzen, damit die Zwischenbilder am Haltepunkt ankommen
	_ruht = 0 if step > 0.0 else _ruht + 1
	if _ruht < 3:
		_update_bodies()


var _ruht := 0


var _served := ""
var _stop_s := 0.0


func _stop_ahead(stops: Array, L: float) -> float:
	## Abstand der Front zum Haltepunkt (Mast + 3 m in Fahrtrichtung) der nächsten Haltestelle voraus
	var best := INF
	for st in stops:
		var target := float(st) + 3.0 * dir
		var d := (target - s) * dir
		if d < -0.5 or target < 0.0 or target > L:
			continue
		if _served == "%d:%d" % [way, int(float(st))]:
			continue
		if d < best:
			best = d
			_stop_s = float(st)
	return best


var _bell_t := 0.0


## Spieler, Wracks und Einsatzwagen auf dem Gleis voraus. Der übrige Verkehr kommt über sees().
func _look_solids(pts: Array) -> void:
	_hit_at = INF
	_hit_t = 0.0
	var tr := system.traffic
	if tr == null:
		return
	var near: Array = []
	for o in tr.solids:
		if not is_instance_valid(o[0]):
			continue                                  # seit dem letzten Bild entfernt
		var own: bool = o[0] is AnimatableBody3D and not (o[0] is AICar)      # Wagenteile von Bahnen, die sieht _look_ahead
		if not own and Vector2(float(o[1]) - head_pos.x, float(o[2]) - head_pos.z).length_squared() < 8100.0:
			near.append(o)
	var p := tr.player as Node3D
	if p != null and not (p is RigidBody3D) and p.global_position.distance_squared_to(head_pos) < 3600.0:
		near.append([p, p.global_position.x, p.global_position.z, p.global_position.y, 1.0, 0.0, 0.3, 0.3, 0.0, 0.0])
	if near.is_empty():
		return
	for k in pts.size():
		var f: Array = pts[k]
		var d := Vector2(f[2], f[3])
		for o in near:
			var rel := Vector2(float(o[1]) - float(f[0]), float(o[2]) - float(f[1]))
			if absf(float(o[3]) - float(f[4])) > 3.5:
				continue                              # auf der Brücke darüber, darunter oder in der Luft
			var c := absf(d.dot(Vector2(o[4], o[5])))
			var sn := sqrt(maxf(1.0 - c * c, 0.0))
			var along := float(o[6]) * c + float(o[7]) * sn
			var x := rel.dot(d)
			if absf(x) - along > 2.0 or absf(rel.cross(d)) > float(o[6]) * sn + float(o[7]) * c + 1.45:
				continue
			var at := dist + float(k + 1) * 4.0 + x - along
			if at < _hit_at:
				_hit_at = at
				_hit_v = maxf(Vector2(o[8], o[9]).dot(d), 0.0)
				_hit_q = o[0] == tr.player and tr.flow.pl_queue


func _sample(d_at: float) -> Vector3:
	## Position auf der Spur bei zurückgelegter Strecke d_at.
	# Die Punkte liegen mindestens 0,8 m auseinander: hinter dem Ziel anfangen und vorgehen, statt vom Kopf aus alle abzulaufen
	var n := trail.size() - 1
	var i := clampi(n - int((float(trail[n][0]) - d_at) / 0.8) - 1, 1, n)
	while i < n and trail[i][0] <= d_at:
		i += 1
	while i > 0 and trail[i - 1][0] > d_at:
		i -= 1
	if i > 0:
		var a: Array = trail[i - 1]
		var b: Array = trail[i]
		var t := clampf((d_at - a[0]) / maxf(b[0] - a[0], 0.001), 0.0, 1.0)
		return (a[1] as Vector3).lerp(b[1], t)
	return trail[0][1]


func _turn_route(p2: Vector2, d2: Vector2) -> void:
	## Linienende (Endstelle): Gegenrichtung derselben Linie übernehmen, die hier beginnt; Anzeige umstellen
	var ref := String(system.routes[route]["ref"])
	for it in system.route_for(p2, d2):
		var ri: int = it[0]
		if ri != route and String(system.routes[ri]["ref"]) == ref and float(it[1]) < 400.0:
			route = ri
			route_s = float(it[1])
			for lb in labels:
				if is_instance_valid(lb):
					(lb as Node).queue_free()
			labels.clear()
			_make_displays()
			return


func _make_displays() -> void:
	## Zielanzeigen: Leerknoten "Display_<art>_<breite cm>_<höhe cm>" im Modell (+Z = Anzeigenormale)
	var ref := ""
	var dest := "Betriebsfahrt"
	if route >= 0:
		var r: Dictionary = system.routes[route]
		ref = String(r["ref"])
		dest = LedSign.clean_dest(String(r["to"]))
	for b in bodies:
		var stack: Array = [b]
		while not stack.is_empty():
			var n: Node = stack.pop_back()
			for c in n.get_children():
				stack.append(c)
			if not String(n.name).begins_with("Display_"):
				continue
			var parts := String(n.name).split("_")
			if parts.size() < 4:
				continue
			var w := float(parts[2]) / 100.0
			var h := float(parts[3]) / 100.0
			var col := LedSign.COLOR
			if parts[1] == "lcd":
				col = Color(0.08, 0.12, 0.06)          # D12DD-Seitenanzeige: grün hinterleuchtetes LCD, dunkle Schrift
			labels.append_array(LedSign.make(n as Node3D, ref, dest, Basis.IDENTITY, Vector3(0, 0, 0.004), w, h,
				parts[1] == "rear", 140.0, col))


func _track_point(d_at: float) -> Vector3:
	## Gleispunkt bei zurückgelegter Strecke d_at; vor dem Kopf linear verlängert
	if d_at <= dist:
		return _sample(d_at)
	var head := system.way_point(way, s)
	var hd := system.way_dir(way, s, dir)
	return head + Vector3(hd.x, 0, hd.y) * (d_at - dist)


func _update_bodies() -> void:
	if not sec_bogies.is_empty() and sec_bogies.size() == bodies.size():
		_update_bodies_bogies()
		return
	var head := system.way_point(way, s)
	for i in bodies.size():
		var off := offsets[i] if i < offsets.size() else 0.0
		var center_d := dist - off
		var c := _sample(center_d)
		var f := _sample(center_d + 2.2)
		var b := _sample(center_d - 2.2)
		if center_d + 2.2 > dist:
			f = head
		var fwd := f - b
		if fwd.length() < 0.01:
			fwd = Vector3(0, 0, -1)
		var basis := Basis.looking_at(fwd.normalized(), Vector3.UP)
		(bodies[i] as AnimatableBody3D).global_transform = Transform3D(basis, c)


func _update_bodies_bogies() -> void:
	## Wie beim echten Multigelenkwagen: Abschnitte mit zwei Drehgestellen folgen deren Gleispunkten (Überhang
	## in Kurven), Sänften ohne Drehgestell hängen zwischen den Gelenken ihrer Nachbarn.
	var n := bodies.size()
	var xfs: Array = []
	xfs.resize(n)
	for i in n:
		var bz: Array = sec_bogies[i]
		var off := offsets[i] if i < offsets.size() else 0.0
		if bz.size() >= 2:
			var zf: float = bz[0]
			var zr: float = bz[bz.size() - 1]
			var pf := _track_point(dist - off - zf)
			var pr := _track_point(dist - off - zr)
			var fwd := pf - pr
			if fwd.length() < 0.01:
				fwd = Vector3(0, 0, -1)
			fwd = fwd.normalized()
			xfs[i] = Transform3D(Basis.looking_at(fwd, Vector3.UP), pr + fwd * zr)
		elif bz.size() == 1:
			# kurzer Mittelwagen mit einem Laufwerk (NGT DX DD): Tangente am Drehgestell
			var zb: float = bz[0]
			var db := dist - off - zb
			var pb := _track_point(db)
			var fwd := _track_point(db + 1.5) - _track_point(db - 1.5)
			if fwd.length() < 0.01:
				fwd = Vector3(0, 0, -1)
			fwd = fwd.normalized()
			xfs[i] = Transform3D(Basis.looking_at(fwd, Vector3.UP), pb + fwd * zb)
	for i in n:
		if xfs[i] != null:
			continue
		var off := offsets[i] if i < offsets.size() else 0.0
		if i > 0 and i < n - 1 and xfs[i - 1] != null and xfs[i + 1] != null:
			var gap_f := (offsets[i] - offsets[i - 1]) - sec_half[i] - sec_half[i - 1]
			var gap_r := (offsets[i + 1] - offsets[i]) - sec_half[i] - sec_half[i + 1]
			var j1: Vector3 = (xfs[i - 1] as Transform3D) * Vector3(0, 0, sec_half[i - 1] + gap_f * 0.5)
			var j2: Vector3 = (xfs[i + 1] as Transform3D) * Vector3(0, 0, -(sec_half[i + 1] + gap_r * 0.5))
			var fwd := (j1 - j2)
			if fwd.length() < 0.01:
				fwd = Vector3(0, 0, -1)
			fwd = fwd.normalized()
			# Mitte so, dass die Gelenkabstände vorn/hinten gleich bleiben
			var c := (j1 + j2) * 0.5 + fwd * ((gap_r - gap_f) * 0.25)
			xfs[i] = Transform3D(Basis.looking_at(fwd, Vector3.UP), c)
		else:
			# Ersatz: Sehne ±2,2 m um die Mitte
			var center_d := dist - off
			var f := _track_point(center_d + 2.2)
			var b := _track_point(center_d - 2.2)
			var fwd := f - b
			if fwd.length() < 0.01:
				fwd = Vector3(0, 0, -1)
			xfs[i] = Transform3D(Basis.looking_at(fwd.normalized(), Vector3.UP), _track_point(center_d))
	for i in n:
		(bodies[i] as AnimatableBody3D).global_transform = xfs[i]
