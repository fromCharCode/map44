class_name ServiceCar
extends AICar
## Andere Taxis und Einsatzfahrzeuge im Verkehr: Polizei (Funkstreifenwagen), Rettungswagen, Feuerwehr.
## Aufbau aus den vorhandenen Fahrzeugmodellen mit Beklebung (Lack-Shader) und Blaulichtbalken, ohne Markenzeichen. Im Einsatz (mission): Blaulicht, Martinshorn (in Software erzeugt), schneller, fährt nach
## kurzem Abbremsen auch bei Rot; die übrigen Fahrzeuge machen Platz (AICar._emergency_yield).

enum Service { TAXI, POLICE, AMBULANCE, FIRE }

const MODEL := {Service.TAXI: "taxi_limousine.glb", Service.POLICE: "kombi_nord.glb", Service.AMBULANCE: "transporter_modern.glb",
	Service.FIRE: "transporter_modern.glb"}
const PAINT := {Service.TAXI: Color(0.93, 0.87, 0.62), Service.POLICE: Color(0.68, 0.70, 0.72), Service.AMBULANCE: Color(0.87, 0.87, 0.85),
	Service.FIRE: Color(0.70, 0.07, 0.06)}

var service := Service.TAXI
var mission := false           # Einsatzfahrt mit Blaulicht und Martinshorn
var target := Vector2.INF      # Einsatzort
var on_scene := false          # steht am Einsatzort (Blaulicht an, Horn aus)
var scene_t := 0.0
var _beacons: Array = []       # [MeshInstance3D, Phase, Fläche]
var _beacon_lights: Array = []
var _siren: AudioStreamPlayer3D
var _blink := 0.0

static var _siren_stream: AudioStreamWAV
static var _beacon_mats := {}


static func model_for(s: int) -> String:
	var f: String = MODEL[s]
	if not ResourceLoader.exists(CarModel.DIR + f):
		f = "limousine_ober.glb" if s == Service.TAXI else "kombi_nord.glb"
	return f


func setup_service(t: Traffic, s: int, edge: int, dir: int, s_edge: float, with_mission: bool, tgt := Vector2.INF, from_slot := -1) -> void:
	service = s as Service
	mission = with_mission and s != Service.TAXI
	target = tgt
	setup(t, model_for(s), PAINT[s], edge, dir, s_edge, from_slot)
	if dead:
		return
	if s != Service.TAXI:
		_livery()
	if mission:
		goal = target if target != Vector2.INF else goal
		goal_k = 9.0
		_start_siren()


func _make_driver() -> void:
	super()
	honker = false
	if service == Service.TAXI:
		drive_fac = clampf(drive_fac, 0.98, 1.10)      # Taxifahrer: zügig, aber regeltreu
		patience = minf(patience, 9.0)
	if mission:
		drive_fac = 1.45
		accel *= 1.35
		brake_comf = 3.4
		yellow_b = 2.0
		t_gap = 0.9
		react_t = 0.3
		patience = 3.0
		a_lat = 3.4
		v_free = 150.0 / 3.6
		v_max = 160.0 / 3.6


func _livery() -> void:
	## Beklebung (Streifen, Schriftzug) als Folie im Lack-Shader und Blaulichtbalken auf dem Dach
	for n in model_root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			if m != null and String(m.resource_name) == "CarPaint":
				mi.set_surface_override_material(i, _livery_paint(CarModel.has_baked_ao(mi.mesh, i)))
	var van := service != Service.POLICE
	var roof_z := -length * 0.08 if not van else -length * 0.24
	var bar := MeshInstance3D.new()
	bar.mesh = _bar_mesh()
	bar.position = Vector3(0, _roof_height(roof_z), roof_z)
	bar.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC
	bar.visibility_range_end = 220.0
	model_root.add_child(bar)
	for i in 2:
		bar.set_surface_override_material(1 + i, _beacon_mat(false))
		_beacons.append([bar, 0.0 if i == 0 else 0.5, 1 + i])
	if mission:
		for sd in [-1.0, 1.0]:
			var ol := OmniLight3D.new()
			ol.light_color = Color(0.15, 0.35, 1.0)
			ol.omni_range = 16.0
			ol.light_energy = 0.0
			ol.shadow_enabled = false
			ol.position = bar.position + Vector3(sd * 0.4, 0.30, 0)
			ol.distance_fade_enabled = true
			ol.distance_fade_begin = 90.0
			ol.distance_fade_length = 30.0
			model_root.add_child(ol)
			_beacon_lights.append(ol)


func _livery_paint(baked: bool) -> ShaderMaterial:
	var key := "s%d%s" % [service, "b" if baked else ""]
	if not CarModel._ai_paint.has(key):
		var m := CarModel.paint_material(PAINT[service], 0.45 if service == Service.POLICE else 0.0, baked)
		m.set_shader_parameter("livery", int(service))
		m.set_shader_parameter("livery_text", load("res://assets/textures/cars/livery.png"))
		CarModel._ai_paint[key] = m
	return CarModel._ai_paint[key]


## Dachhöhe an der Stelle z (Modellkoordinaten) aus dem Fernmodell, damit der Balken weder schwebt noch eintaucht
func _roof_height(z: float) -> float:
	var far := model_root.find_child("Far", true, false) as MeshInstance3D
	if far == null:
		return _box_size.y + 0.4
	var best := 0.0
	for i in far.mesh.get_surface_count():
		for v in far.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array:
			if absf(v.x) < 0.35 and absf(v.z - z) < 0.45:
				best = maxf(best, v.y)
	return best


## Lichtbalken: flacher Träger mit zwei gerundeten blauen Hauben (Fläche 0 Träger, 1 links, 2 rechts)
static func _bar_mesh() -> ArrayMesh:
	if CarModel._ai_light.has("bar"):                    # wird mit den Fahrzeugmaterialien beim Beenden geleert
		return CarModel._ai_light["bar"]
	var bar := ArrayMesh.new()
	bar.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _loft(-0.56, 0.56, 0.012, 0.055, 0.135, 0.02, 3))
	bar.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _loft(-0.55, -0.13, 0.055, 0.150, 0.125, 0.05, 8))
	bar.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _loft(0.13, 0.55, 0.055, 0.150, 0.125, 0.05, 8))
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.13, 0.13, 0.135)
	m.roughness = 0.45
	bar.surface_set_material(0, m)
	CarModel._ai_light["bar"] = bar
	return bar


## Gerundeter Quader entlang x: Querschnitt mit runden Oberkanten, an den Enden eingezogen
static func _loft(x0: float, x1: float, y0: float, y1: float, hz: float, r: float, seg: int) -> Array:
	var prof: Array = [Vector2(-hz, y0)]
	for i in seg + 1:
		var a := PI - PI * 0.5 * i / seg
		prof.append(Vector2(-hz + r + cos(a) * r, y1 - r + sin(a) * r))
	for i in seg + 1:
		var a := PI * 0.5 - PI * 0.5 * i / seg
		prof.append(Vector2(hz - r + cos(a) * r, y1 - r + sin(a) * r))
	prof.append(Vector2(hz, y0))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var rows: Array = []
	for i in seg + 1:
		var a := PI * 0.5 * i / seg
		rows.append([x0 + r * (1.0 - cos(a)), r * (1.0 - sin(a))])      # Lage und Einzug: an der Stirn am stärksten
	for i in seg + 1:
		var a := PI * 0.5 * i / seg
		rows.append([x1 - r * (1.0 - sin(a)), r * (1.0 - cos(a))])
	var pt := func(row: Array, k: int) -> Vector3:
		var p: Vector2 = prof[k]
		var e: float = row[1]
		return Vector3(row[0], y0 + (p.y - y0) * (1.0 - 0.75 * e / (y1 - y0)), p.x * (1.0 - 0.75 * e / hz))
	for i in rows.size() - 1:
		for k in prof.size() - 1:
			var a: Vector3 = pt.call(rows[i], k)
			var b: Vector3 = pt.call(rows[i + 1], k)
			var c: Vector3 = pt.call(rows[i + 1], k + 1)
			var d: Vector3 = pt.call(rows[i], k + 1)
			for v in [a, b, c, a, c, d]:
				st.add_vertex(v)
	for e in [0, rows.size() - 1]:
		for k in range(1, prof.size() - 1):
			var tri := [pt.call(rows[e], 0), pt.call(rows[e], k + 1), pt.call(rows[e], k)]
			if e == 0:
				tri.reverse()
			for v in tri:
				st.add_vertex(v)
	st.generate_normals()
	return st.commit_to_arrays()


static func _beacon_mat(on: bool) -> StandardMaterial3D:
	if not _beacon_mats.has(on):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.03, 0.10, 0.52)
		m.roughness = 0.08
		m.metallic_specular = 0.6
		if on:
			m.emission_enabled = true
			m.emission = Color(0.12, 0.36, 1.0)
			m.emission_energy_multiplier = 7.0
		_beacon_mats[on] = m
	return _beacon_mats[on]


static func siren_stream() -> AudioStreamWAV:
	## Martinshorn als Folgetonhorn (Quarte, rund 440/585 Hz, Wechsel alle 0,75 s), mit Obertönen – selbst erzeugt
	if _siren_stream != null:
		return _siren_stream
	var rate := 22050
	var n := int(rate * 3.0)
	var data := PackedByteArray()
	data.resize(n * 2)
	var ph := 0.0
	for i in n:
		var t := float(i) / rate
		var f := 440.0 if fposmod(t, 1.5) < 0.75 else 585.0
		ph += TAU * f / rate
		var edge := minf(fposmod(t, 0.75), 0.75 - fposmod(t, 0.75))
		var env := clampf(edge / 0.02, 0.0, 1.0)
		var v := (sin(ph) * 0.55 + sin(ph * 2.0) * 0.28 + sin(ph * 3.0) * 0.14 + sin(ph * 4.0) * 0.06) * env
		data.encode_s16(i * 2, int(clampf(v, -1.0, 1.0) * 26000.0))
	var st := AudioStreamWAV.new()
	st.format = AudioStreamWAV.FORMAT_16_BITS
	st.mix_rate = rate
	st.stereo = false
	st.data = data
	st.loop_mode = AudioStreamWAV.LOOP_FORWARD
	st.loop_begin = 0
	st.loop_end = n
	_siren_stream = st
	return st


func _start_siren() -> void:
	if _siren != null or OS.has_feature("headless") or DisplayServer.get_name() == "headless":
		return
	_siren = AudioStreamPlayer3D.new()
	_siren.stream = siren_stream()
	_siren.unit_size = 22.0
	_siren.max_distance = 420.0
	_siren.volume_db = 2.0
	_siren.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_PHYSICS_STEP
	_siren.bus = "Master"
	add_child(_siren)
	_siren.play()


var _path: Array = []          # berechneter Weg zum Einsatzort: [[kante, richtung], …]
var _path_tries := 0


func _choose_next() -> Array:
	if mission and target != Vector2.INF:
		goal = target
		if _path.is_empty() and _path_tries < 6:
			_path_tries += 1
			_path = traffic.route_to(cur_node, target, 3500, cur_edge)
		while not _path.is_empty():
			var step: Array = _path.pop_front()
			for o in traffic.out_edges.get(cur_node, []):
				if int(o[0]) == int(step[0]) and int(o[1]) == int(step[1]):
					return [int(step[0]), int(step[1])]
			_path.clear()                             # vom Weg abgekommen: beim nächsten Knoten neu rechnen
		return traffic.pick_next(cur_node, cur_edge, last_tangent, goal, goal_k)
	return super()


func _other_exit(tt: PackedInt32Array) -> int:
	## Zum Einsatzort nicht irgendwo abbiegen: von jeder erlaubten Ausfahrt weiterrechnen, die schnellste gewinnt
	if not mission or target == Vector2.INF:
		return super(tt)
	var best := tt[0]
	var best_c := INF
	for de in tt:
		var e: Dictionary = traffic.edges[de >> 1]
		var p := traffic.route_to(traffic.flow.net.dir_node(de), target, 1500, de >> 1)
		var c := traffic.route_cost + float(e["len"]) / maxf(float(e["speed"]) / 3.6, 6.0)
		if c < best_c:
			best_c = c
			best = de
			_path = p
	return best


var _pass_t := 0.0             # Zeit (s), in der noch vorbeigefahren wird


func _passes_lead() -> bool:
	return (_pass_t > 0.0 and _flow_lead != -3) or super()      # eine Straßenbahn kann nicht ausweichen und kaum bremsen


## Einsatzfahrt: An stehenden und langsamen Fahrzeugen vorbeifahren, die anderen fahren zur Seite. Auf mehreren Streifen durch
## die Rettungsgasse zwischen dem linken und dem nächsten Streifen, sonst links. Der Verkehrsfluss kennt dieses Vorbeifahren
## nicht, deshalb prüft das Fahrzeug den Platz neben sich selbst. Rückgabe: Tempo, das dabei erlaubt ist.
func _pass_limit() -> float:
	_pass_t = maxf(_pass_t - THINK, 0.0)
	if _flow_why == 1 and _flow_lead != -3 and _flow_a < 0.3 and speed < v_cruise * 0.7:
		_pass_t = 3.0
	if _pass_t <= 0.0:
		_yield_shift = 0.0
		return INF
	_yield_shift = -lane_w * 0.5 if lane_cnt > 1 and lane_no == lane_cnt - 1 else (lane_w * 0.5 if lane_cnt > 1 and lane_no == lane_cnt - 2 else 2.3)
	var cap := 11.0
	var my_y := lane_shift - _side
	for o in traffic.nearby_obstacles(pos, 42.0):
		var a := o as AICar
		if a == null or a == self or a.slot < 0 or a.wrecked:
			continue                                  # Bahnen, Wracks und der Spieler: _solids
		var pr := _route_project(Vector2(a.pos.x, a.pos.z))
		if pr.x < 0.0:
			continue
		var gap := pr.x - a.length * 0.5
		var free := absf(pr.y - my_y) - (a.width + width) * 0.5
		# Wer in meiner Richtung mitfährt, bremst mich nur bis auf sein Tempo plus Überschuss. Ohne das führe die
		# Einsatzfahrt neben rollendem Verkehr dauerhaft im Schritttempo.
		var va := maxf(a.speed * Vector2(-sin(a.heading), -cos(a.heading)).dot(_rp_dir), 0.0)
		if free < 0.12:
			# noch nicht daran vorbei: bis kurz dahinter, dabei langsam weiter ausscheren
			cap = minf(cap, maxf(sqrt(va * va + pow(_stop_speed(gap - 1.2), 2.0)), 1.1 if gap > 0.6 else 0.0))
		elif gap < 14.0:
			cap = minf(cap, va + 4.0 + minf(free, 1.0) * 5.0)
	return cap


func _special_limit(delta: float) -> float:
	if not mission:
		return INF
	if on_scene:
		return 0.0
	var pass_v := _pass_limit()
	if target != Vector2.INF:
		var d := Vector2(pos.x, pos.z).distance_to(target)
		if d < 34.0 and speed < 1.0:
			arrive()
			return 0.0
		if d < 22.0:
			return 0.0
		# Führt der Weg wieder davon (Gegenfahrbahn, Einbahnstraße) und ist noch weit: hier halten, den Rest geht man zu Fuß
		_near_d = minf(_near_d, d)
		if d < 48.0 and d > _near_d + 1.5 and _path.size() + _plan_left() > 6:
			_walk = true
		# im Stau kurz vor der Unfallstelle: aussteigen und das letzte Stück laufen
		_stall = _stall + delta if speed < 0.6 and d < 60.0 else 0.0
		# kein Weg mehr (Sackgasse, gesperrte Zufahrt): hier abstellen
		_lost = _lost + delta if speed < 0.6 and _path.is_empty() and _plan_left() <= 1 else 0.0
		if _walk or _stall > 9.0 or _lost > 6.0:
			if speed < 1.0:
				arrive()
			return 0.0
		if d < 80.0:
			return minf(pass_v, maxf(3.0, d * 0.22))
	return pass_v


var _near_d := INF             # kleinster Abstand zum Einsatzort bisher
var _walk := false
var _stall := 0.0
var _lost := 0.0


## Kanten, die im Plan noch vor mir liegen
func _plan_left() -> int:
	return traffic.flow.plan[slot].size() if slot >= 0 else 0


func arrive() -> void:
	on_scene = true
	speed = 0.0
	if _siren:
		_siren.stop()


func standing() -> bool:
	return mission and on_scene


func flow_kind() -> int:
	return 2 if mission else 0


func _physics_process(delta: float) -> void:
	if mission and on_scene:
		scene_t += delta                             # steht am Einsatzort
		return
	super(delta)


func end_mission() -> void:
	## Einsatz beendet: normal weiterfahren
	mission = false
	on_scene = false
	target = Vector2.INF
	goal = Vector2.INF
	goal_k = 1.2
	if _siren:
		_siren.stop()
	for b in _beacons:
		(b[0] as MeshInstance3D).set_surface_override_material(b[2], _beacon_mat(false))
	for l in _beacon_lights:
		(l as OmniLight3D).light_energy = 0.0
	super._make_driver()


func _process(delta: float) -> void:
	if not mission or _beacons.is_empty():
		return
	_blink = fposmod(_blink + delta * 2.2, 1.0)
	for i in _beacons.size():
		var b: Array = _beacons[i]
		var on := fposmod(_blink + float(b[1]), 1.0) < 0.28 or (fposmod(_blink + float(b[1]), 1.0) > 0.38 and fposmod(_blink + float(b[1]), 1.0) < 0.5)
		(b[0] as MeshInstance3D).set_surface_override_material(b[2], _beacon_mat(on))
		if i < _beacon_lights.size():
			(_beacon_lights[i] as OmniLight3D).light_energy = 5.0 if on else 0.0
