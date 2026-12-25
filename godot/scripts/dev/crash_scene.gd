class_name CrashScene
## Unfallbilder und Bildzeiten in der Stadt (Entwickler). Aufruf aus dem Grafik-Labor (live_shot.gd) über kleine Skripte:
##   static func run(main): return await CrashScene.cars(main)
## Vier beschädigte Taxis stehen hintereinander auf der Fahrbahn. Gemessen wird immer dieselbe Szene mit gleicher Kamera,
## nur der Brand ändert sich.

const FILE := "taxi_limousine.glb"
const SIZE := Vector3(1.88, 1.12, 4.7)
const FROM := Vector2(1203.67, -1382.54)             # Fahrbahn am Albertplatz, stadtauswärts, 12,75 m breit
const TO := Vector2(1196.29, -1410.47)
## Standort und Ziel der Kamera im Koordinatensystem des ersten Wagens (−z ist vorn), Bildwinkel
const VIEWS := {
	"nah": [Vector3(1.9, 1.55, -5.0), Vector3(0.0, 0.85, -1.4), 60.0],
	"schraeg": [Vector3(4.6, 1.7, -7.2), Vector3(0.0, 1.1, 0.0), 60.0],
	"links": [Vector3(4.6, 1.7, -7.2), Vector3(0.0, 1.1, 0.0), 60.0],
	"rechts": [Vector3(4.85, 1.7, -7.04), Vector3(0.25, 1.1, 0.16), 60.0],      # 0,3 m quer zur Blickrichtung versetzt
	"alle": [Vector3(6.5, 3.4, -9.5), Vector3(0.0, 1.0, 8.0), 70.0],
	"fern": [Vector3(7.0, 3.4, -27.0), Vector3(0.0, 1.0, 8.0), 60.0],      # alle vier Wagen weiter als 25 m weg
	"60m": [Vector3(5.0, 1.8, -60.0), Vector3(0.0, 1.5, 0.0), 30.0],
	"200m": [Vector3(6.0, 40.0, -200.0), Vector3(0.0, 4.0, 0.0), 15.0]             # über den Baumkronen, unten verdecken sie den Platz,
}

const DRIFT := 0.05                                  # so weit darf die Kontrollmessung vom Anfang abweichen
const LIMIT := {1: INF, 2: 1.5, 4: 2.5}              # erlaubte Mehrkosten je Bild (ms) nach Zahl der Brände im Bild

const FLOOR := 10.0                                  # ms: Kürzere Bilder liegen zu nah an der Grenze von 120 Hz (8,3 ms)

static var _cars: Array = []
static var _hidden := 0                              # gemessene Bilder bei verdecktem Fenster, macOS zeichnet dann nicht
static var _begun := 0                               # Beginn der ersten Messung (ms)
static var _traffic: Traffic


static func _wait(main: Node, s: float) -> void:
	await main.get_tree().create_timer(s).timeout


static func _road() -> Transform3D:
	var d := (TO - FROM).normalized()
	return Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.y)), Vector3(FROM.x, 0.0, FROM.y))


## Vier Taxis aufstellen und am Bug eindrücken
static func cars(main: Node) -> String:
	var r := _road()
	for i in 4:
		var w := DamageWreck.new()
		main.add_child(w)
		var p := r * Vector3(-1.6 if i % 2 == 0 else 1.8, 0.0, -20.0 + 6.4 * i)
		w.global_transform = Transform3D(r.basis, Vector3(p.x, float(main.world.height_at(p.x, p.z)) + 0.08, p.z))
		var m: Node3D = CarModel.make_ai(FILE, Color(0.62, 0.58, 0.44), 0.5)["root"]
		w.add_child(m)
		w.setup(m, SIZE, 0.0, 1450.0, FILE)
		w.damage = CarDamage.new()
		w.damage.setup(w, m, {})
		w.damage.file = FILE
		_cars.append(w)
	await _wait(main, 1.5)
	for w: DamageWreck in _cars:
		w.damage.strike(Vector3(0.45, 0.6, -2.2), Vector3(0, 0, 1), 15.0, 725.0)
	await _wait(main, 3.0)
	var out := PackedStringArray()
	for w: DamageWreck in _cars:
		var p := w.global_position
		out.append("%.2f m über Grund, Delle %.0f mm" % [p.y - float(main.world.height_at(p.x, p.z)), w.damage.last_depth * 1000.0])
	return "WAGEN " + ", ".join(out)


## Die ersten n Wagen brennen, die anderen nicht. Der Brand wird festgehalten, damit jede Messung dieselbe Stärke sieht
static func fire(main: Node, n: int, power := 0.95) -> String:
	if n > 0 and not _cars.is_empty() and not _cars[0].damage._ready:
		return "BRAND nicht möglich, die Wagen sind heil"
	for i in _cars.size():
		var mech = _cars[i].damage.mech
		mech.fire = power if i < n else 0.0
		mech.burnt = 0.5 if i < n else mech.burnt
		mech._may_blast = false
		# Motor kalt und Kühler leer: Dampf und Ölrauch würden sonst auch in der Szene ohne Brand gezeichnet
		mech.dead = true
		mech.coolant = 0.0
		mech.temp = 0.3
		if i >= n and mech._fire != null and is_instance_valid(mech._fire):
			mech._fire.queue_free()
			mech._fire = null
	await _wait(main, 7.0)                               # der Qualm braucht 5,5 s, bis er vollständig steht
	return "BRAND %d Wagen" % n


static func view(main: Node, key: String) -> String:
	var v: Array = VIEWS[key]
	var x: Transform3D = _cars[0].global_transform if not _cars.is_empty() else _road()
	var cam: Camera3D = main.fly_cam
	if key in ["60m", "200m"]:
		# Auf diese Entfernung steht fast immer etwas im Weg, deshalb die nächste freie Richtung suchen
		var text := _aim(main, x * (v[1] as Vector3), x.basis * (v[0] as Vector3), 60.0 if key == "60m" else 200.0, (v[0] as Vector3).y, v[2])
		await _wait(main, 1.2)
		return "BLICK %s: %s" % [key, text]
	var at: Vector3 = x * (v[0] as Vector3)
	at.y = maxf(at.y, float(main.world.height_at(at.x, at.z)) + 1.0)
	cam.global_position = at
	cam.look_at(x * (v[1] as Vector3), Vector3.UP)
	cam.fov = v[2]
	await _wait(main, 1.2)
	return "BLICK %s: %s" % [key, "frei" if _clear(main, cam.global_position, x * (v[1] as Vector3), _trees()) else "VERDECKT"]


## Alle Bäume der geladenen Kacheln. Ihr Laub hat keinen Körper, ein Strahl fände es nicht
static func _trees() -> PackedVector3Array:
	var out := PackedVector3Array()
	var seen := {}
	for v in Breakables.tree_bodies.values():
		if is_instance_valid(v[0]) and not seen.has(v[0]):
			seen[v[0]] = true
			out.append_array((v[0] as Dressing).tree_data["pos"])
	return out


## Freie Sicht vom Auge zum Ziel? Hindernisse näher als 3,5 m am Ziel gehören zum Unfall
static func _clear(main: Node, eye: Vector3, at: Vector3, trees: PackedVector3Array) -> bool:
	var space := (main as Node3D).get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var ball := SphereShape3D.new()
	ball.radius = 0.45
	q.shape = ball
	q.transform.origin = eye
	q.collision_mask = 1
	if not space.intersect_shape(q, 1).is_empty():
		return false
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(eye, at, 1))
	if not hit.is_empty() and (hit["position"] as Vector3).distance_to(at) > 3.5:
		return false
	# Auch neben dem Ziel darf keine nahe Hauswand das halbe Bild füllen
	var way := at - eye
	for side in [-0.32, 0.32]:
		var end := eye + way.normalized().rotated(Vector3.UP, side) * minf(way.length() * 0.45, 40.0)
		if not space.intersect_ray(PhysicsRayQueryParameters3D.create(eye, end, 1)).is_empty():
			return false
	var a := Vector2(eye.x, eye.z)
	var ab := Vector2(at.x, at.z) - a
	for t in trees:
		var k := clampf((Vector2(t.x, t.z) - a).dot(ab) / maxf(ab.length_squared(), 0.01), 0.0, 1.0)
		var d := (a + ab * k).distance_to(Vector2(t.x, t.z))
		var up := lerpf(eye.y, at.y, k) - t.y
		if d < (4.0 if up > 1.6 else 0.6) and up < 13.0 and Vector2(t.x, t.z).distance_to(Vector2(at.x, at.z)) > 1.5:
			return false
	return true


## Kamera im Abstand dist vor das Ziel setzen, möglichst in Richtung dir. Ist dort etwas im Weg, die nächste freie Richtung
static func _aim(main: Node, at: Vector3, dir: Vector3, dist: float, high: float, fov: float) -> String:
	var cam: Camera3D = main.fly_cam
	var trees := _trees()
	var flat := Vector3(dir.x, 0, dir.z).normalized()
	cam.fov = fov
	for up in [0.0, 1.5, 5.0, 12.0]:
		for i in 24:
			var ang := deg_to_rad(15.0 * ceilf(i / 2.0) * (1.0 if i % 2 == 0 else -1.0))
			var eye := at + flat.rotated(Vector3.UP, ang) * dist
			eye.y = float(main.world.height_at(eye.x, eye.z)) + high + float(up)
			if _clear(main, eye, at, trees):
				cam.global_position = eye
				cam.look_at(at, Vector3.UP)
				return "frei, %.0f Grad gedreht, %.1f m hoch" % [rad_to_deg(ang), high + float(up)]
	cam.global_position = at + flat * dist + Vector3(0, high, 0)
	cam.look_at(at, Vector3.UP)
	return "VERDECKT aus jeder Richtung"


## Bildzeit über n Bilder ohne Deckel. Verglichen wird das Mittel ohne die schnellsten und langsamsten zehn Prozent: Einzelne
## Aussetzer zählen nicht mit, und anders als beim Median verschluckt der Takt des Bildschirms keine kleinen Unterschiede.
## Die GPU-Zeit bleibt weg, Godot liefert sie unter Metal nicht
static func measure(main: Node, label: String, n := 240) -> Dictionary:
	var rid := main.get_viewport().get_viewport_rid()
	var cap := Engine.max_fps
	Engine.max_fps = 0
	for i in 30:
		await main.get_tree().process_frame
	var ft := PackedFloat32Array()
	var cpu := 0.0
	var own := 0.0
	var was := Time.get_ticks_usec()
	for i in n:
		await main.get_tree().process_frame
		var now := Time.get_ticks_usec()
		ft.append((now - was) / 1000.0)
		was = now
		_hidden += int(not DisplayServer.window_can_draw())
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(rid) + RenderingServer.get_frame_setup_time_cpu()
		if CarDamage._spent_in >= Engine.get_process_frames() - 1:
			own = maxf(own, CarDamage.spent / 1000.0)
	Engine.max_fps = cap
	var info := PackedStringArray()
	for kind in [Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_TYPE_SHADOW]:
		info.append("%d Aufrufe, %.2f Mio. Dreiecke" % [main.get_viewport().get_render_info(kind, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),
			main.get_viewport().get_render_info(kind, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME) / 1e6])
	ft.sort()
	var mean := 0.0
	var cut := n / 10
	for i in range(cut, n - cut):
		mean += ft[i] / (n - 2 * cut)
	var text := "MESSUNG %-26s Bild %.2f ms (Median %.2f, 95 %% unter %.2f, längstes %.2f), GPU nicht verfügbar, CPU %.2f ms, Schadensrechnung höchstens %.2f ms, sichtbar %s, Schatten %s" % [
		label, mean, ft[n / 2], ft[int(n * 0.95)], ft[n - 1], cpu / n, own, info[0], info[1]]
	return {"text": text, "bild": mean}


## Ist die Szene ohne Brand so leicht, dass die Bildrate an der Grenze des Bildschirms liegt, verschwänden die Mehrkosten in
## der Wartezeit. Dann wird die Auflösung für alle Fälle gleich angehoben
static func _load_up(main: Node, key: String) -> String:
	var vp := main.get_viewport()
	var was := vp.scaling_3d_scale
	while true:
		var ms: float = (await measure(main, "Probe", 60))["bild"]
		if ms >= FLOOR or vp.scaling_3d_scale >= 1.99:
			return "AUFLÖSUNG %s: Faktor %.2f (vorher %.2f), Bild ohne Brand %.2f ms, %s" % [key, vp.scaling_3d_scale, was, ms,
				("frei von der Bildgrenze" + ("" if is_equal_approx(vp.scaling_3d_scale, was) else ", Kosten gelten für die höhere Auflösung")) if ms >= FLOOR else "NICHT verwertbar, liegt an der Bildgrenze"]
		vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR          # über 1 geht es nur so
		vp.scaling_3d_scale = minf(vp.scaling_3d_scale * 1.25, 2.0)
		await _wait(main, 0.6)
	return ""


## Ohne Brand, dann ein, zwei und vier Brände, am Ende wieder ohne. Die letzte Messung zeigt, wie weit der Rechner in der
## Zwischenzeit langsamer geworden ist. Weicht sie zu stark ab, folgt ein zweiter Durchgang, solange die Sitzung das hergibt
static func fires(main: Node, key := "nah") -> String:
	_hidden = 0
	if _begun == 0:
		_begun = Time.get_ticks_msec()
	var out := PackedStringArray()
	await fire(main, 0)
	await view(main, key)
	var vp := main.get_viewport()
	var mode := vp.scaling_3d_mode
	var size := vp.scaling_3d_scale
	out.append(await _load_up(main, key))
	for go in 2:
		var first := await measure(main, key + ", ohne Brand")
		out.append(first["text"])
		var list := {}
		for n in LIMIT:
			await fire(main, n)
			list[n] = await measure(main, "%s, Brände: %d" % [key, n])
			out.append(list[n]["text"])
		await fire(main, 0)
		var last := await measure(main, key + ", wieder ohne")
		out.append(last["text"])
		var off := absf(last["bild"] / first["bild"] - 1.0)
		var sane := true                                 # ein Brand kann ein Bild nicht schneller machen
		for n in list:
			var b: float = list[n]["bild"] - 0.5 * (first["bild"] + last["bild"])
			var top: float = LIMIT[n]
			sane = sane and b > -0.2
			out.append("KOSTEN (vorläufig) %s, Brände: %d: Bild %+.2f ms%s" % [key, n, b,
				"" if top == INF else ", erlaubt %.1f, %s" % [top, "eingehalten" if b <= top else "ÜBERSCHRITTEN"]])
		out.append("KONTROLLE %s: Abweichung %.1f %%, %s" % [key, off * 100.0, "NICHT verwertbar, Fenster war verdeckt" if _hidden > 0 else "verwertbar" if sane and off <= DRIFT and minf(first["bild"], last["bild"]) >= 0.95 * FLOOR else "NICHT verwertbar"])
		if (sane and off <= DRIFT) or Time.get_ticks_msec() - _begun > 100000:
			break
	vp.scaling_3d_scale = size
	vp.scaling_3d_mode = mode
	return "\n".join(out)


static func clear(main: Node) -> void:
	for w in _cars:
		if is_instance_valid(w):
			w.queue_free()
	_cars.clear()
	main.fly_cam.make_current()                          # nach steam() gehört das Bild noch der Spielkamera
	await _wait(main, 0.5)


## Spielerwagen mit leckem Kühler, aus der Sicht der Spielkamera (mode wie in CamRig: 0 Verfolger, 2 Cockpit). hot stellt die
## Motortemperatur ein: 0,5 heißt, das Kühlmittel läuft aus, 0,95 heißt, der Motor ist überhitzt. Er fährt dabei 40 km/h, denn
## im Fahrtwind zieht der Dampf anders ab als im Stand
static func steam(main: Node, mode: int, hot: float) -> String:
	await clear(main)
	var r := _road()
	var p := PlayerCar.new()
	main.add_child(p)
	p.setup()
	p.override_input = true
	var at := r * Vector3(-1.6, 0.0, 2.0)
	p.global_transform = Transform3D(r.basis, Vector3(at.x, float(main.world.height_at(at.x, at.z)) + 0.1, at.z))
	var rig := CamRig.new()
	main.add_child(rig)
	rig.setup(p)
	rig.mode = mode
	rig.cam.make_current()
	var layer := CanvasLayer.new()                       # Balken und Meldungen gehören mit ins Bild
	layer.layer = 5
	main.add_child(layer)
	var hud := Hud.new()
	layer.add_child(hud)
	hud.car = p
	hud.env_mgr = main.env_mgr
	hud.world = main.world
	hud.index = main.world
	hud.cam_rig = rig
	_cars.append(layer)
	_cars.append(rig)
	_cars.append(p)
	await _wait(main, 1.0)
	for i in 2:                                          # zwei Auffahrunfälle, wie im Fall SERIE von crash_motion.gd
		p.damage.strike(Vector3(0.3 - 0.6 * i, 0.6, -2.2), Vector3(0, 0, 1), 11.0, 725.0)
		await _wait(main, 0.6)
	p.damage.mech.coolant = 0.6 if hot < 0.8 else 0.0
	p.damage.mech.temp = hot
	p.linear_velocity = -r.basis.z * 40.0 / 3.6
	for k in p.wheels:
		p.wheels[k]["omega"] = 40.0 / 3.6 / PlayerCar.WHEEL_R
	p.gear = 2
	p.in_throttle = 0.25
	await _wait(main, 2.0)
	return "DAMPF Ansicht %d: Front %.2f, Dampf %.2f, Temperatur %.2f, Leistung %.0f %%, %.0f km/h, Hinweis „%s“" % [
		mode, p.damage.front, p.damage.mech.steam, p.engine_temp, p.engine_health * 100.0, p.linear_velocity.length() * 3.6, p.engine_note]


## Verkehr einschalten: Die freie Kamera hat keinen, sie steht hier an Stelle des Spielers
static func traffic(main: Node, n: int, s: float) -> String:
	if _traffic == null or not is_instance_valid(_traffic):
		_traffic = Traffic.new()
		_traffic.name = "Traffic"
		_traffic.ignore_player = true
		main.add_child(_traffic)
		_traffic.setup(main.world, Dressing.new(), main.fly_cam, main.fly_cam)
		for g in main.pending_graphs:
			_traffic.add_graph(g[0], g[1])
		_traffic.trams = main.trams
		_traffic.accidents_enabled = false
		DamageFx.of(main).warm()
	_traffic.target_count = n
	await _wait(main, s)
	return "VERKEHR %d Fahrzeuge" % _traffic.cars.size()


## Zwei Wagen in Kameranähe stoßen zusammen, mit denselben Aufrufen wie Traffic._accident_tick. Gemessen werden die 3 s
## vor und nach dem Stoß
static func crash(main: Node) -> String:
	var cam: Camera3D = main.fly_cam
	var list: Array = _traffic.cars.filter(func(c: AICar) -> bool: return not (c.is_bus or c is ServiceCar or c.wrecked or c.dead))
	if list.size() < 2:
		return "UNFALL zu wenig Fahrzeuge"
	var best := INF
	var a: AICar
	var b: AICar
	for x: AICar in list:
		for y: AICar in list:
			if x == y:
				continue
			var d := x.pos.distance_to(y.pos) + 0.15 * x.pos.distance_to(cam.global_position)
			if d < best:
				best = d
				a = x
				b = y
	var fa := Vector3(-sin(a.heading), 0.0, -cos(a.heading))
	var fb := Vector3(-sin(b.heading), 0.0, -cos(b.heading))
	cam.global_position = a.pos + fa * 7.0 + Vector3(-fa.z, 0, fa.x) * 4.5 + Vector3(0, 2.0, 0)
	cam.look_at(a.pos + Vector3(0, 0.8, 0), Vector3.UP)
	cam.fov = 60.0
	await _wait(main, 0.6)
	var before: String = (await measure(main, "Verkehr vor dem Unfall", 180))["text"]
	cam.global_position = a.pos + fa * 7.0 + Vector3(-fa.z, 0, fa.x) * 4.5 + Vector3(0, 2.0, 0)
	cam.look_at(a.pos + Vector3(0, 0.8, 0), Vector3.UP)
	a.player_impact(-fa * 8.0, 0.8, a.pos + fa * a.front_ext + Vector3(0, 0.6, 0), fa)
	b.player_impact(-fb * 5.5, -0.5, b.pos + fb * b.front_ext + Vector3(0, 0.6, 0), fb)
	var after: String = (await measure(main, "Verkehr mit Unfall", 180))["text"]
	return "UNFALL Abstand der beiden %.1f m, %d Fahrzeuge\n%s\n%s" % [a.pos.distance_to(b.pos), _traffic.cars.size(), before, after]


## Wagen mit 50 km/h gegen den nächsten kleinen Straßenbaum. Die Kamera steht seitlich
static func tree(main: Node) -> String:
	var cam: Camera3D = main.fly_cam
	var at := Vector3.INF
	for v in Breakables.tree_bodies.values():
		if not is_instance_valid(v[0]):
			continue
		var pos: PackedVector3Array = (v[0] as Dressing).tree_data["pos"]
		for e in (v[1] as PackedInt32Array):
			if pos[e].distance_to(cam.global_position) < at.distance_to(cam.global_position) or at == Vector3.INF:
				at = pos[e]
	if at == Vector3.INF:
		return "BAUM keiner in der Nähe"
	# freie Anfahrt suchen: 9 m Anlauf und 4 m Auslauf ohne Hindernis
	var space := (main as Node3D).get_world_3d().direct_space_state
	var dir := Vector3.ZERO
	for i in 24:
		var d := Vector3(sin(i * TAU / 24.0), 0, cos(i * TAU / 24.0))
		var free := true
		for off in [-0.9, 0.9]:
			var side := Vector3(-d.z, 0, d.x) * float(off) + Vector3(0, 0.7, 0)
			if not space.intersect_ray(PhysicsRayQueryParameters3D.create(at - d * 9.0 + side, at + d * 4.0 + side, 1)).is_empty():
				free = false
		if free:
			dir = d
			break
	if dir == Vector3.ZERO:
		return "BAUM bei (%.0f, %.0f) ohne freie Anfahrt" % [at.x, at.z]
	var w := DamageWreck.new()
	main.add_child(w)
	var p := at - dir * 8.0
	w.global_transform = Transform3D(Basis(Vector3.UP, atan2(-dir.x, -dir.z)), Vector3(p.x, float(main.world.height_at(p.x, p.z)) + 0.1, p.z))
	var m: Node3D = CarModel.make_ai(FILE, Color(0.62, 0.58, 0.44), 0.5)["root"]
	w.add_child(m)
	w.setup(m, SIZE, 0.0, 1450.0, FILE)
	w.damage = CarDamage.new()
	w.damage.setup(w, m, {})
	w.damage.file = FILE
	# nicht unter dem Laub des Nachbarbaums
	var seen := _aim(main, at + Vector3(0, 1.0, 0), Vector3(-dir.z, 0, dir.x) - dir * 0.6, 7.0, 1.5, 65.0)
	await _wait(main, 1.0)
	var trees := Breakables._debris.size()
	w.brake = 0.0                                        # sonst bremst das Wrack mit blockierten Rädern schon vor dem Baum
	w.linear_velocity = dir * 50.0 / 3.6
	var deep := 0.0
	var fast := 50.0 / 3.6
	var hits := PackedStringArray()
	var close := INF                                     # geringster Abstand zum Stamm: zeigt, ob der Wagen ihn verfehlt hat
	for i in 135:
		await main.get_tree().physics_frame
		deep = maxf(deep, w.damage.last_depth)
		close = minf(close, Vector2(w.global_position.x - at.x, w.global_position.z - at.z).length())
		# Was hat den Wagen gebremst? Kleine Bäume haben keinen Knoten und erscheinen als „ohne Knoten“
		var now := w.linear_velocity.length()
		if fast - now > 0.8 and hits.size() < 6:
			var by := PackedStringArray()
			for b in w.get_colliding_bodies():
				by.append("%s (%s)" % [b.name, b.get_parent().name])
			hits.append("%.2f s: %.1f auf %.1f m/s an %s" % [i / 90.0, fast, now, "ohne Knoten" if by.is_empty() else ", ".join(by)])
		fast = now
	_cars.append(w)
	seen = _aim(main, w.global_position + Vector3(0, 0.8, 0), Vector3(-dir.z, 0, dir.x) + dir * 0.6, 7.5, 1.7, 65.0)
	return "BAUM bei (%.0f, %.0f), Trümmerkörper %d, tiefste Delle %.0f mm, geringster Abstand %.1f m, jetzt %.1f m mit %.1f m/s, Blick %s" % [
		at.x, at.z, Breakables._debris.size() - trees, deep * 1000.0, close, w.global_position.distance_to(at), w.linear_velocity.length(), seen] + "\nBAUM gebremst: " + "; ".join(hits)


static var _row: Array = []                          # [Formen der Gruppe, MultiMeshes, Nummer des umgefahrenen Teils, dessen Orte]


## Reihe gleicher Schilder, Poller oder Masten in Kameranähe suchen und die Kamera davorstellen. Nachweis dafür, dass ein
## umgefahrenes Teil die übrigen der Gruppe nicht mit verschwinden lässt
static func row(main: Node) -> String:
	await clear(main)
	var cam: Camera3D = main.fly_cam
	var space := (main as Node3D).get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var ball := SphereShape3D.new()
	ball.radius = 120.0
	q.shape = ball
	q.transform.origin = cam.global_position
	q.collision_mask = Breakables.LAYER
	var groups := {}
	for h in space.intersect_shape(q, 512):
		var body := h["collider"] as CollisionObject3D
		if body == null:
			continue
		var cs := body.shape_owner_get_owner(body.shape_find_owner(int(h["shape"]))) as CollisionShape3D
		if cs == null or not cs.has_meta("brk"):
			continue
		var mms: Array = (cs.get_meta("brk") as Array)[0]
		if mms.is_empty():
			continue
		var id := (mms[0] as MultiMesh).get_instance_id()
		if not groups.has(id):
			groups[id] = []
		groups[id].append(cs)
	# je Gruppe das Teil mit den meisten Nachbarn im Umkreis von 9 m, dazu ein Standpunkt mit freiem Blick auf alle
	var best := 2
	var from := Vector3.ZERO
	var to := Vector3.ZERO
	for id in groups:
		for mid: CollisionShape3D in groups[id]:
			var near: Array = groups[id].filter(func(c): return c.global_position.distance_to(mid.global_position) < 9.0)
			if near.size() <= best:
				continue
			for i in 16:
				var eye := mid.global_position + Vector3(sin(i * TAU / 16.0), 0.0, cos(i * TAU / 16.0)) * 12.0
				eye.y = float(main.world.height_at(eye.x, eye.z)) + 1.8
				var free := true
				for c: CollisionShape3D in near:
					var ray := PhysicsRayQueryParameters3D.create(eye, c.global_position + Vector3(0, 0.2, 0), 1)
					var hit := space.intersect_ray(ray)
					if not hit.is_empty() and (hit["position"] as Vector3).distance_to(c.global_position) > 1.2:
						free = false
				if free:
					best = near.size()
					near.erase(mid)
					_row = [near, (mid.get_meta("brk") as Array)[0], int((mid.get_meta("brk") as Array)[1]), mid]
					from = eye
					to = mid.global_position
					break
	if from == Vector3.ZERO:
		_row = []
		return "REIHE keine freie Gruppe im Umkreis, %d Gruppen geprüft" % groups.size()
	cam.global_position = from
	cam.look_at(to, Vector3.UP)
	cam.fov = 60.0
	await _wait(main, 1.5)
	return "REIHE %d gleiche Teile im Bild bei (%.0f, %.0f), %s" % [_row[0].size() + 1, to.x, to.z, _hull(cam)]


static func _hull(cam: Camera3D) -> String:
	var a := (_row[1][0] as MultiMesh).get_aabb()
	return "Mitte der Hülle %.0f m von der Kamera, Höhe der Hülle %.0f m" % [a.get_center().distance_to(cam.global_position), a.size.y]


## Das mittlere Teil umfahren, mit derselben Funktion wie im Spiel. Das Auto ist ein leerer Körper abseits des Bilds
static func knock(main: Node) -> String:
	if _row.is_empty():
		return "UMGEFAHREN entfällt, keine Reihe"
	var cs: CollisionShape3D = _row[3]
	var car := RigidBody3D.new()
	car.mass = 1450.0
	car.freeze = true
	main.add_child(car)
	car.global_position = cs.global_position + Vector3(0, 60, 0)
	var dir: Vector3 = main.fly_cam.global_basis.x
	dir.y = 0.0
	Breakables._break(car, cs, cs.get_meta("brk"), dir.normalized() * 14.0, 14.0)
	_cars.append(car)
	await _wait(main, 2.5)
	return "UMGEFAHREN, " + _hull(main.fly_cam)


## Gegenprobe: dasselbe Teil wie früher 2.000 m unter die Karte setzen (on), danach wieder an seinen Ort
static func sink(main: Node, on: bool) -> String:
	if _row.is_empty():
		return "GEGENPROBE entfällt, keine Reihe"
	var idx: int = _row[2]
	var tiny := Basis.from_scale(Vector3.ONE * 0.0001)
	if on:
		_row.append([])
		for mm: MultiMesh in _row[1]:
			_row[4].append(mm.get_instance_transform(idx).origin)
			mm.set_instance_transform(idx, Transform3D(tiny, Vector3(0, -2000, 0)))
	else:
		for i in (_row[1] as Array).size():
			(_row[1][i] as MultiMesh).set_instance_transform(idx, Transform3D(tiny, _row[4][i]))
	await _wait(main, 1.0)
	return "GEGENPROBE früheres Verhalten %s, %s" % ["an" if on else "aus", _hull(main.fly_cam)]


## Dieselben vier Wagen abwechselnd heil und beschädigt, gleiche Kamera. Der Wechsel trennt die Kosten des Schadens vom
## langsamen Gang des Rechners: Jede Messung mit Schaden steht zwischen zwei Messungen ohne
static func swap(main: Node, key := "alle", rounds := 3) -> String:
	_hidden = 0
	await fire(main, 0)
	await view(main, key)
	var vp := main.get_viewport()
	var mode := vp.scaling_3d_mode
	var size := vp.scaling_3d_scale
	var out := PackedStringArray([await _load_up(main, key)])
	var heal := PackedFloat32Array()
	var hurt := PackedFloat32Array()
	for i in rounds + 1:
		for w: DamageWreck in _cars:
			w.damage.repair()
		DamageDebris.clear()
		await _wait(main, 1.0)
		var m := await measure(main, "%s, vier heile Wagen" % key, 180)
		heal.append(m["bild"])
		out.append(m["text"])
		if i == rounds:
			break
		await _dent(main)
		m = await measure(main, "%s, vier beschädigte Wagen" % key, 180)
		hurt.append(m["bild"])
		out.append(m["text"])
	var diff := PackedFloat32Array()
	for i in hurt.size():
		diff.append(hurt[i] - 0.5 * (heal[i] + heal[i + 1]))
	diff.sort()
	var lo := heal.duplicate()
	lo.sort()
	var off := lo[lo.size() - 1] / lo[0] - 1.0
	out.append("SCHADENSKOSTEN %s, vier Wagen: Bild %+.2f ms (kleinster Wert %+.2f, größter %+.2f), heile Szene schwankt um %.1f %%, %s" % [
		key, diff[diff.size() / 2], diff[0], diff[diff.size() - 1], off * 100.0, "NICHT verwertbar, Fenster war verdeckt" if _hidden > 0 else "verwertbar" if off <= DRIFT and lo[0] >= 0.95 * FLOOR else "NICHT verwertbar"])
	vp.scaling_3d_scale = size
	vp.scaling_3d_mode = mode
	await _dent(main)
	return "\n".join(out)


## Alle vier Wagen am Bug eindrücken. Ohne Treffer gibt es kein Schadensmodell, ein heiler Wagen kann auch nicht brennen
static func _dent(main: Node) -> void:
	for w: DamageWreck in _cars:
		w.damage.strike(Vector3(0.45, 0.6, -2.2), Vector3(0, 0, 1), 15.0, 725.0)
	await _wait(main, 0.2)
	for w: DamageWreck in _cars:                         # nur die Schäden zählen, nicht der Dampf aus dem Kühler
		w.damage.mech.dead = true
		w.damage.mech.coolant = 0.0
		w.damage.mech._wet = 0.0
		w.damage.mech.temp = 0.3
	await _wait(main, 3.0)


## Echter Zusammenstoß in der Stadt mit dem Spielerwagen: Die Physik stellt den Kontakt fest, nichts wird von Hand ausgelöst.
## what: „auto“ (Verkehrsauto von vorn), „laterne“ (nächster Mast mit freier Anfahrt), „bahn“ (die fahrende Bahn trifft den Wagen,
## der quer auf dem Gleis steht). Rückgabe: Tempo, Schaden, Bildzeiten vor und nach dem Stoß
static func smash(main: Node, what: String) -> String:
	await clear(main)
	var cam: Camera3D = main.fly_cam
	var from := Transform3D.IDENTITY                     # Standort des Wagens, −z ist vorn
	var kmh := 50.0
	var foe: Object = null
	match what:
		"laterne":
			from = _to_lamp(main)
			kmh = 42.0                                   # unter 45 km/h bleibt der Mast stehen
			if from == Transform3D.IDENTITY:
				return "STOSS laterne: kein Mast mit freier Anfahrt in der Nähe"
		"auto":
			var best := INF
			for c: AICar in (_traffic.cars if _traffic != null and is_instance_valid(_traffic) else []):
				if c.is_bus or c is ServiceCar or c.wrecked or c.dead or c.speed < 6.0:
					continue
				var d := c.pos.distance_to(cam.global_position)
				if d < best:
					best = d
					foe = c
			if foe == null:
				return "STOSS auto: kein fahrendes Auto in der Nähe"
			var h: float = foe.heading
			var fwd := Vector3(-sin(h), 0, -cos(h))
			from = Transform3D(Basis(Vector3.UP, h + PI), foe.pos + fwd * (20.0 + float(foe.speed)) + Vector3(fwd.z, 0, -fwd.x) * 0.45)
		"bahn":
			var best := INF
			for t: TramUnit in main.trams.trams:
				if t.bodies.is_empty() or t.speed < 5.0:
					continue
				var d := (t.bodies[0] as Node3D).global_position.distance_to(cam.global_position)
				if d < best:
					best = d
					foe = t
			if foe == null:
				return "STOSS bahn: keine fahrende Bahn, %d Bahnen geladen" % main.trams.trams.size()
			var b: Transform3D = (foe.bodies[0] as Node3D).global_transform
			var f := -b.basis.z.normalized()
			from = Transform3D(Basis(Vector3.UP, atan2(-f.x, -f.z) + PI * 0.5), b.origin + f * (8.0 + float(foe.speed) * 1.6))
			kmh = 0.0
	from.origin.y = float(main.world.height_at(from.origin.x, from.origin.z)) + 0.1
	var p := PlayerCar.new()
	main.add_child(p)
	p.setup()
	p.override_input = true
	p.global_transform = from
	_cars.append(p)
	var v := -from.basis.z * kmh / 3.6
	p.linear_velocity = v
	for k in p.wheels:
		p.wheels[k]["omega"] = kmh / 3.6 / PlayerCar.WHEEL_R
	p.gear = 2 if kmh > 0.0 else 0
	# Kamera schräg vor der Stelle, an der es kracht
	var hit := from.origin + v.normalized() * (9.0 if what == "laterne" else 12.0) if kmh > 0.0 else from.origin
	var eye := hit + from.basis.x * (6.0 if what != "bahn" else 5.0) + (from.basis.z * -3.0 if what != "bahn" else from.basis.z * 6.5)
	cam.global_position = Vector3(eye.x, float(main.world.height_at(eye.x, eye.z)) + 1.9, eye.z)
	cam.look_at(hit + Vector3(0, 0.8, 0), Vector3.UP)
	cam.fov = 60.0
	var before := PackedFloat32Array()
	var after := PackedFloat32Array()
	var was := Time.get_ticks_usec()
	var step := Engine.get_physics_frames()
	var left := 4.0                                      # Spielzeit: bei langen Bildern läuft die Physik langsamer als die Uhr
	var at_hit := 0.0
	var own := 0.0
	var fast := kmh / 3.6
	var deep := 0.0                                      # tiefste Beule, nicht die des letzten Nachstoßes
	var foe_deep := 0.0
	while left > 0.0:
		await main.get_tree().process_frame
		var now := Time.get_ticks_usec()
		var ms := (now - was) / 1000.0
		was = now
		var tick := Engine.get_physics_frames()
		left -= float(tick - step) / Engine.physics_ticks_per_second
		step = tick
		if p.damage.total < 0.01 and p.damage._task < 0:
			before.append(ms)
			fast = p.linear_velocity.length()
			if left < 0.5 and at_hit == 0.0:
				break
		else:
			if at_hit == 0.0:
				at_hit = fast * 3.6
				left = 2.5
				cam.look_at(p.global_position + Vector3(0, 0.7, 0), Vector3.UP)
			after.append(ms)
			own = maxf(own, CarDamage.spent / 1000.0)
			deep = maxf(deep, p.damage.last_depth)
			var fd := _foe_damage(foe)
			foe_deep = maxf(foe_deep, fd.last_depth if fd != null else 0.0)
	before.sort()
	after.sort()
	if after.is_empty():
		return "STOSS %s: kein Kontakt, Wagen %.1f m neben der Stelle, noch %.0f km/h" % [what, p.global_position.distance_to(hit), p.linear_velocity.length() * 3.6]
	# Sonst schräg vor den Bug. Vor der Bahn von oben, denn die getroffene Tür zeigt zur Bahn und ist verdeckt
	var fwd := -p.global_basis.z
	var way := fwd + p.global_basis.x * 0.9
	if what == "bahn":
		var f := -((foe.bodies[0] as Node3D).global_basis.z).normalized()
		way = f * 0.8 + fwd * 0.6
	elif what == "laterne":
		way = p.global_basis.x + fwd * 0.35
	var seen := _aim(main, p.global_position + Vector3(0, 0.7, 0), way, 6.5 if what != "bahn" else 7.5, 1.9 if what != "bahn" else 3.4, 60.0)
	var d := p.damage
	var text := "STOSS %s: eigenes Tempo %.0f km/h, Schaden vorn %.2f hinten %.2f links %.2f rechts %.2f gesamt %.2f, Delle %.0f mm, danach %.0f km/h" % [
		what, kmh if what == "bahn" else at_hit, d.front, d.rear, d.left, d.right, d.total, deep * 1000.0, p.linear_velocity.length() * 3.6]
	if what == "auto" and is_instance_valid(foe):
		var fd: CarDamage = foe.get("damage")
		text += ", Gegner %s" % ("ohne Schaden" if fd == null else "%.0f mm, gesamt %.2f" % [foe_deep * 1000.0, fd.total])
	elif what == "bahn" and is_instance_valid(foe):
		var fd := CarDamage.of_tram(foe.bodies[0])
		text += ", Bahn mit %.0f km/h, Delle %.0f mm, gerissene Scheiben %d" % [float(foe.speed) * 3.6, foe_deep * 1000.0, Array(fd._pane).filter(func(q: Vector4) -> bool: return q.w > 0.01).size()]
	return text + ", Blick " + seen + "\nBILDZEIT %s: vorher Median %.1f ms, längstes %.1f, nach dem Stoß Median %.1f, längstes %.1f, Schadensrechnung höchstens %.2f ms" % [
		what, before[before.size() / 2], before[before.size() - 1], after[after.size() / 2], after[after.size() - 1], own]


static func _foe_damage(foe: Object) -> CarDamage:
	if not is_instance_valid(foe):
		return null
	return CarDamage.of_tram(foe.bodies[0]) if foe is TramUnit else foe.get("damage") as CarDamage


## Laterne oder Ampelmast mit 9 m freiem Anlauf suchen. Rückgabe: Start des Wagens, der Mast steht 30 cm neben der Mitte
static func _to_lamp(main: Node) -> Transform3D:
	var cam: Camera3D = main.fly_cam
	var space := (main as Node3D).get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var ball := SphereShape3D.new()
	ball.radius = 90.0
	q.shape = ball
	q.transform.origin = cam.global_position
	q.collision_mask = Breakables.LAYER
	var list: Array = []
	for h in space.intersect_shape(q, 512):
		var body := h["collider"] as CollisionObject3D
		if body == null:
			continue
		var cs := body.shape_owner_get_owner(body.shape_find_owner(int(h["shape"]))) as CollisionShape3D
		if cs != null and cs.has_meta("brk") and float((cs.get_meta("brk") as Array)[4]) >= 110.0:
			list.append(cs)
	list.sort_custom(func(a, b): return a.global_position.distance_to(cam.global_position) < b.global_position.distance_to(cam.global_position))
	for cs: CollisionShape3D in list:
		var at := cs.global_position
		at.y = float(main.world.height_at(at.x, at.z))
		for i in 24:
			var d := Vector3(sin(i * TAU / 24.0), 0, cos(i * TAU / 24.0))
			var side := Vector3(-d.z, 0, d.x)
			var free := true
			for off in [-0.95, -0.5, 0.0, 0.5, 0.95]:
				var o: Vector3 = side * float(off) + Vector3(0, 0.7, 0)
				if not space.intersect_ray(PhysicsRayQueryParameters3D.create(at - d * 12.0 + o, at - d * 0.4 + o, 1)).is_empty():
					free = false
					break
			for s in [3.0, 6.0, 9.0, 12.0]:                    # und ebener Boden, eine Bordsteinkante ist erlaubt
				var g := at - d * float(s)
				if absf(float(main.world.height_at(g.x, g.z)) - at.y) > 0.30:
					free = false
			if free:
				return Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.z)), at - d * 9.0 + side * 0.3)
	return Transform3D.IDENTITY
