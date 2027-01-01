class_name Walker
extends CharacterBody3D
## Spielfigur zu Fuß: aussteigen, durch die Stadt laufen, wieder einsteigen.
##
## Aufteilung: Hier stehen Bewegung, Zusammenstöße, Figur und Schritte. Ein- und Aussteigen und der Taxiruf stehen in main.gd,
## die Kamera führt CamRig (walk_cam), damit Verkehr, Detailstufen und Klang weiter dieselbe Kamera sehen.
##
## Steuerung (controls.gd, Aktionen walk_*): W/S/A/D, Pfeile oder linker Stick gehen, Umschalt bzw. A/RB rennen, Leertaste bzw. X
## springen, F Figur wechseln. Gelaufen wird immer in Blickrichtung der Kamera.
## Kennwerte: Gehen 1,8 m/s (zügiger Fußgänger), Rennen 4,9 m/s, Stufen bis 0,45 m nimmt die Figur ohne Sprung.

const LAYER := 64                    # eigene Ebene: Autos des Spielers und Trümmer schieben die Figur nicht, sie prüft selbst
const RADIUS := 0.26
const HEIGHT := 1.76
const V_WALK := 1.8
const V_RUN := 4.9
const V_JUMP := 4.1                  # ergibt rund 0,85 m Sprunghöhe
const GRAVITY := 9.81
const STEP := 0.45                   # höchste Stufe ohne Sprung (Bordstein, Treppe, Bahnsteig)
const WATER_DEEP := 1.15             # tiefer watet niemand

## Figuren zur Wahl: Modell, Oberteil, Hose, Schuhe, Haar (wie Peds.MODELS, die ersten beiden mit Texturen)
const FIGURES := [
	["ped_mann1", Color(0.11, 0.14, 0.20), Color(0.13, 0.17, 0.27), Color(0.20, 0.13, 0.09), Color(0.17, 0.11, 0.07)],
	["ped_frau1", Color(0.42, 0.17, 0.17), Color(0.10, 0.12, 0.18), Color(0.10, 0.09, 0.09), Color(0.30, 0.18, 0.10)],
	["ped_mann2", Color(0.32, 0.34, 0.26), Color(0.20, 0.21, 0.24), Color(0.12, 0.11, 0.11), Color(0.07, 0.06, 0.05)],
	["ped_frau3", Color(0.17, 0.28, 0.42), Color(0.12, 0.12, 0.14), Color(0.55, 0.55, 0.53), Color(0.58, 0.44, 0.26)],
	["ped_mann5", Color(0.52, 0.46, 0.36), Color(0.16, 0.20, 0.31), Color(0.30, 0.20, 0.12), Color(0.36, 0.33, 0.30)],
	["ped_senior", Color(0.30, 0.30, 0.31), Color(0.26, 0.23, 0.19), Color(0.10, 0.08, 0.07), Color(0.80, 0.79, 0.77)],
]
const MATTER := ["stein", "gras", "kies"]

var world: World
var main: Node
var active := false
var cam_yaw := 0.0                   # Blickrichtung der Kamera, setzt CamRig
var speed := 0.0
var run := false
var override_input := false          # Prüflauf: Richtung und Tempo kommen aus test_dir
var test_dir := Vector2.ZERO         # Weltrichtung (x, z), Länge 0..1
var test_run := false
var last_safe := Vector3.ZERO
var on_road := false                 # steht auf einer Fahrbahn: der Verkehr hält davor (Peds.on_road_pts)
var kick := 0.0                      # Stoß für die Kamera, CamRig liest und setzt zurück
var steps_up := 0                    # Zählwerke für den Prüflauf
var knocks := 0

var _fig := -1
var _node: Node3D
var _anim: AnimationPlayer
var _meshes: Array[MeshInstance3D] = []
var _walk_v := 1.28
var _run_v := 2.93
var _cur := ""
var _yaw := 0.0
var _lean := 0.0
var _vis_y := 0.0                    # Höhenversatz des Modells nach einer Stufe, klingt ab
var _air := 0.0
var _down := 0.0                     # Restzeit am Boden nach einem Zusammenstoß
var _tilt := 0.0
var _stride := 0.0
var _road_t := 0.0
var _matter := "stein"
var _wade := 0.0                     # Wassertiefe, so weit steht die Figur im Wasser
var _sink := 0.0
var _snd: Array[AudioStreamPlayer3D] = []
var _snd_i := 0
var _streams := {}
var _ghost := false                  # Ich-Ansicht: Figur wirft nur noch Schatten
var _rng := RandomNumberGenerator.new()


func setup(m: Node, w: World) -> void:
	main = m
	world = w
	collision_layer = LAYER
	collision_mask = 1 | 2 | 4
	floor_max_angle = deg_to_rad(50.0)
	floor_snap_length = 0.35
	safe_margin = 0.02
	# Bahnsteige von Wagen dürfen die Figur nicht mitreißen: Autos sind keine Plattformen
	platform_floor_layers = 0
	platform_wall_layers = 0
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = RADIUS
	cap.height = HEIGHT
	cs.shape = cap
	cs.position.y = HEIGHT * 0.5
	add_child(cs)
	for i in 3:
		var p := AudioStreamPlayer3D.new()
		p.max_distance = 30.0
		p.unit_size = 3.0
		add_child(p)
		_snd.append(p)
	for m2: String in MATTER:
		_streams[m2] = []
		for k in range(1, 6):
			var f := "res://assets/audio/foot/%s_%d.wav" % [m2, k]
			if ResourceLoader.exists(f):
				(_streams[m2] as Array).append(load(f))
	visible = false
	process_mode = Node.PROCESS_MODE_PAUSABLE
	set_physics_process(false)
	set_process(false)


# --- Figur --------------------------------------------------------------------------------------
func set_figure(i: int) -> void:
	i = posmod(i, FIGURES.size())
	if i == _fig and _node:
		return
	_fig = i
	if _node:
		_node.queue_free()
	_meshes.clear()
	_anim = null
	_cur = ""
	var def: Array = FIGURES[i]
	var path := Peds.DIR + String(def[0]) + ".glb"
	if not ResourceLoader.exists(path):
		_node = Node3D.new()
		add_child(_node)
		return
	_node = (load(path) as PackedScene).instantiate() as Node3D
	CarModel.gi_receive(_node)
	add_child(_node)
	_anim = _node.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var h := HEIGHT
	var cut := 1.0
	var arm := _node.find_child("Armature", true, false)
	var walk := 1.33
	var rn := 2.0
	if arm and arm.has_meta("extras"):
		var ex: Dictionary = arm.get_meta("extras")
		walk = float(ex.get("walk_len", walk))
		rn = float(ex.get("run_len", rn))
		h = float(ex.get("height", h))
		cut = float(ex.get("cut", 1.0))
	if _anim:
		_anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		for nm in _anim.get_animation_list():
			_anim.get_animation(nm).loop_mode = Animation.LOOP_LINEAR
		_walk_v = walk / maxf(_anim.get_animation("Walk").length, 0.1) if _anim.has_animation("Walk") else 1.28
		_run_v = rn / maxf(_anim.get_animation("Run").length, 0.1) if _anim.has_animation("Run") else 2.93
	var mats := Peds.mats_of(_node)
	var kind := 0.0 if String(def[0]).begins_with("ped_frau") else (3.0 if String(def[0]).begins_with("ped_senior") else 1.0)
	for q: MeshInstance3D in _node.find_children("*", "MeshInstance3D", true, false):
		q.lod_bias = 3.0
		Peds.fit(q, mats)
		_meshes.append(q)
		for kv in [["c_skin", Color(0.79, 0.60, 0.50)], ["c_hair", def[4]], ["c_top", def[1]], ["c_bottom", def[2]], ["c_shoes", def[3]],
				["c_acc", Color(0.25, 0.16, 0.10)], ["c_top2", Color(0.74, 0.74, 0.72)]]:
			var l := (kv[1] as Color).srgb_to_linear()
			q.set_instance_shader_parameter(kv[0], Vector3(l.r, l.g, l.b))
		q.set_instance_shader_parameter("c_look", Vector4(h, 0.4, cut, kind))
	var was := _ghost
	_ghost = false
	set_ghost(was)


func figure() -> int:
	return _fig


## Ich-Ansicht: Die Kamera sitzt im Kopf. Die Figur bleibt als Schatten erhalten.
func set_ghost(on: bool) -> void:
	if on == _ghost:
		return
	_ghost = on
	for q in _meshes:
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if on else GeometryInstance3D.SHADOW_CASTING_SETTING_ON


# --- An und aus -----------------------------------------------------------------------------------
func start(pos: Vector3, yaw: float) -> void:
	global_position = pos
	_yaw = yaw
	cam_yaw = yaw
	velocity = Vector3.ZERO
	speed = 0.0
	_vis_y = 0.0
	_down = 0.0
	_tilt = 0.0
	_air = 0.0
	last_safe = pos
	active = true
	visible = true
	set_physics_process(true)
	set_process(true)
	reset_physics_interpolation()
	_road_t = 0.0


func stop() -> void:
	active = false
	visible = false
	on_road = false
	set_physics_process(false)
	set_process(false)


## Als Fahrgast (mitfahrt.gd): Der Körper ruht und stößt nirgends an, sein Ort wandert mit dem Fahrzeug, damit Welt, Verkehr und Karte
## um ihn herum weiter geladen werden. Der Verkehr darf ihn nicht für einen Fußgänger auf der Fahrbahn halten.
func aufsteigen() -> void:
	velocity = Vector3.ZERO
	speed = 0.0
	on_road = false
	_down = 0.0
	visible = false
	collision_layer = 0
	set_physics_process(false)
	set_process(false)


func absteigen(pos: Vector3, yaw: float) -> void:
	collision_layer = LAYER
	set_ghost(false)
	start(pos, yaw)


func eye() -> Vector3:
	return get_global_transform_interpolated().origin + Vector3(0, 1.63 + _vis_y * 0.7 - _sink, 0)


func facing() -> float:
	return _yaw


# --- Bewegung -------------------------------------------------------------------------------------
func _wish() -> Vector2:
	## gewünschte Weltrichtung (x, z), Länge 0..1
	if override_input:
		run = test_run
		return test_dir
	var v := Input.get_vector("walk_left", "walk_right", "walk_back", "walk_fwd", 0.12)
	run = Input.is_action_pressed("walk_run")
	if v == Vector2.ZERO:
		return v
	var f := Vector2(-sin(cam_yaw), -cos(cam_yaw))
	var r := Vector2(-f.y, f.x)
	return (f * v.y + r * v.x).limit_length(1.0)


func _physics_process(dt: float) -> void:
	var w := _wish()
	if _down > 0.0:
		_down -= dt
		w = Vector2.ZERO
	var want := w * (V_RUN if run else V_WALK) * (1.0 - 0.55 * clampf(_wade, 0.0, 1.0))
	var h := Vector2(velocity.x, velocity.z)
	var floor_ := is_on_floor()
	# Ein Mensch erreicht Gehtempo in gut 0,2 s und Lauftempo in 0,6 s, in der Luft lenkt er kaum noch
	var acc := (11.0 if want.length() > h.length() else 15.0) if floor_ else 2.0
	if _down > 0.0:
		acc = 5.0
	h = h.move_toward(want, acc * dt)
	velocity.x = h.x
	velocity.z = h.y
	if floor_:
		_air = 0.0
		if not override_input and _down <= 0.0 and Input.is_action_just_pressed("walk_jump"):
			velocity.y = V_JUMP
			floor_ = false
		else:
			velocity.y = minf(velocity.y, 0.0)
	if not floor_:
		_air += dt
		velocity.y = maxf(velocity.y - GRAVITY * dt, -45.0)
	var before := global_position
	move_and_slide()
	if w != Vector2.ZERO and velocity.y <= 0.01 and _air < 0.15 and is_on_wall():
		_step_up(Vector3(w.x, 0, w.y).normalized(), before)
	speed = Vector2(global_position.x - before.x, global_position.z - before.z).length() / dt
	_people()
	_vehicles()
	_ground(dt)


func _step_up(dir: Vector3, before: Vector3) -> void:
	## Stufe nehmen: hoch, vor, wieder herunter. Nur wenn oben Platz ist und dort ein Boden liegt
	var t := global_transform
	if test_move(t, Vector3.UP * STEP):
		return
	t.origin.y += STEP
	var ahead := dir * 0.14
	if test_move(t, ahead):
		return
	t.origin += ahead
	var col := KinematicCollision3D.new()
	if not test_move(t, Vector3.DOWN * STEP, col):
		return
	var up := STEP - col.get_travel().length()
	if up < 0.02 or col.get_normal().y < 0.64:
		return
	t.origin += col.get_travel()
	# nicht vorspringen: nur so weit wie ein normaler Schritt dieses Zeitabschnitts, mindestens auf die Kante
	global_position = t.origin
	_vis_y = clampf(_vis_y - up, -0.5, 0.5)
	steps_up += 1
	if before.y > global_position.y + 1.0:
		global_position = before


func _people() -> void:
	## Fußgänger haben keinen Körper: sanft auseinanderschieben, statt durch sie hindurchzulaufen
	var pd: Peds = main.peds
	if pd == null:
		return
	var me := Vector2(global_position.x, global_position.z)
	for p in pd.peds:
		var q: Vector2 = p.pos
		var d := me - q
		var l2 := d.length_squared()
		if l2 > 0.2 or l2 < 0.0001:
			continue
		var l := sqrt(l2)
		var off := d / l * (0.447 - l)
		if not test_move(global_transform, Vector3(off.x, 0, off.y)):
			global_position += Vector3(off.x, 0, off.y)
			me += off


func _vehicles() -> void:
	## Fahrende Autos und Bahnen: Wer angefahren wird, geht zu Boden und steht wieder auf
	if _down > 0.0:
		return
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		var o := c.get_collider(0)
		if o is AICar:
			_hit((o as AICar).velocity(), c.get_normal(0))
			return
		if o is AnimatableBody3D:
			_hit(c.get_collider_velocity(0), c.get_normal(0))
			return
	var tr: Traffic = main.traffic
	if tr == null:
		return
	for c2 in tr.cars:
		var a := c2 as AICar
		var q := a.world_pos()
		var dx := global_position.x - q.x
		var dz := global_position.z - q.z
		if dx * dx + dz * dz > 49.0 or absf(global_position.y - q.y) > 2.5:
			continue
		var f := Vector2(-sin(a.heading), -cos(a.heading))
		var along := dx * f.x + dz * f.y
		var side := dx * -f.y + dz * f.x
		if absf(along) < a.length * 0.5 + 0.1 and absf(side) < a.width * 0.5 + 0.1:
			_hit(a.velocity(), Vector3(-f.y * signf(side), 0, f.x * signf(side)))
			return


func _hit(v: Vector3, n: Vector3) -> void:
	v.y = 0.0
	var s := v.length()
	if s < 2.2:
		return
	knocks += 1
	kick = clampf(s * 0.02, 0.05, 0.25)
	velocity = v.limit_length(9.0) * 0.75 + n * 1.5 + Vector3(0, clampf(s * 0.22, 0.8, 2.6), 0)
	_down = clampf(0.9 + s * 0.05, 1.0, 1.9)
	if main.audio and s > 3.0:
		(main.audio as CarAudio)._shot("bump", 0.7)


## Liegt p auf einer Fahrbahn, mindestens rand Meter vom Bord entfernt?
func fahrbahn(p: Vector3, rand := 0.1) -> bool:
	var hit: Dictionary = world.nearest(p.x, p.z, 14.0)
	if hit.is_empty():
		return false
	var r: Dictionary = hit["road"]
	return String(r["cls"]) in ROADS and absf(float(hit["py"]) - p.y) < 2.5 and float(hit["d"]) < float(r["width"]) * 0.5 - rand


func _ground(dt: float) -> void:
	## Untergrund, Fahrbahn, Wasser und Notrettung, fünfmal je Sekunde
	_road_t -= dt
	if _road_t > 0.0:
		return
	_road_t = 0.2
	var p := global_position
	on_road = fahrbahn(p)
	var s: Vector3 = world.surface_at(p.x, p.z)
	_matter = "stein" if s.y < 0.02 else ("gras" if s.y >= 0.05 else "kies")
	if not world.has_ground(p.x, p.z):
		return
	var g := world.height_at(p.x, p.z)
	# Wasser: Das Gelände führt unter der Elbe weiter. Zu tief gewatet oder von der Brücke gesprungen: zurück ans Ufer
	var wet := water_depth(p)
	_wade = minf(wet, WATER_DEEP)
	if wet > WATER_DEEP:
		if main.hud:
			main.hud.message("Zu tief: zurück ans Ufer", 2.5)
		_rescue()
		return
	if p.y < g - 4.0 and not Tunnels.inside(p):
		_rescue()
		return
	if is_on_floor() and wet < 0.05 and _down <= 0.0:
		last_safe = p


const ROADS := ["motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link", "secondary", "secondary_link", "tertiary",
	"tertiary_link", "residential", "unclassified", "living_street", "service"]


var _ponds := {}                     # Kachel -> [[Umriss, Rechteck, Pegel oder NAN für die Elbe], …]


func water_depth(p: Vector3) -> float:
	## Wassertiefe an dieser Stelle (Elbe, Teiche, Becken), 0 an Land. Das Gelände endet am Wasserspiegel, ein Flussbett gibt es nicht:
	## Die Tiefe folgt deshalb aus dem Abstand zum Ufer, 28 cm je Meter
	var t := world.tile_at(p.x, p.z)
	if t == null:
		return 0.0
	if not _ponds.has(t.key):
		var l := []
		var line := Water.center_line()
		for w: Dictionary in t.city.get("water", []):
			var pts := PackedVector2Array()
			var box := Rect2()
			for q in w["rings"][0]:
				pts.append(Vector2(q[0], q[1]))
				box = Rect2(pts[0], Vector2.ZERO) if pts.size() == 1 else box.expand(pts[pts.size() - 1])
			l.append([pts, box, NAN if Water.is_elbe(w, line) else float(w["level"])])
		if _ponds.size() > 6:
			_ponds.clear()
		_ponds[t.key] = l
	var q2 := Vector2(p.x, p.z)
	for w2: Array in _ponds[t.key]:
		var y := float(w2[2])
		if is_nan(y):
			y = Water.ELBE[0] * p.x + Water.ELBE[1] * p.z + Water.ELBE[2]
		if p.y < y + 0.35 and (w2[1] as Rect2).has_point(q2) and Geometry2D.is_point_in_polygon(q2, w2[0]):
			var ring: PackedVector2Array = w2[0]
			var near := INF
			for i in ring.size():
				near = minf(near, q2.distance_squared_to(Geometry2D.get_closest_point_to_segment(q2, ring[i], ring[(i + 1) % ring.size()])))
			return maxf(y - p.y, minf(sqrt(near) * 0.28, 2.0))
	return 0.0


func _rescue() -> void:
	velocity = Vector3.ZERO
	_wade = 0.0
	_sink = 0.0
	global_position = last_safe + Vector3(0, 0.3, 0)
	reset_physics_interpolation()


# --- Aussehen und Schritte ------------------------------------------------------------------------
func _process(dt: float) -> void:
	if _node == null:
		return
	var h := Vector2(velocity.x, velocity.z)
	var turn := 0.0
	if h.length() > 0.25 and _down <= 0.0:
		var want := atan2(-h.x, -h.y)
		var old := _yaw
		_yaw = lerp_angle(_yaw, want, 1.0 - exp(-11.0 * dt))
		turn = angle_difference(old, _yaw) / maxf(dt, 0.001)
	_lean = lerpf(_lean, clampf(-turn * speed * 0.012, -0.16, 0.16), 1.0 - exp(-7.0 * dt))
	_vis_y = lerpf(_vis_y, 0.0, 1.0 - exp(-13.0 * dt))
	_sink = lerpf(_sink, _wade if is_on_floor() else 0.0, 1.0 - exp(-4.0 * dt))
	# Nach einem Stoß liegt die Figur kurz und richtet sich wieder auf
	var lie := clampf(_down / 0.45, 0.0, 1.0) if _down > 0.0 else 0.0
	_tilt = move_toward(_tilt, lie * 1.42, dt * (6.0 if lie * 1.42 > _tilt else 2.6))
	var b := Basis(Vector3.UP, _yaw) * Basis(Vector3.RIGHT, _tilt) * Basis(Vector3.BACK, _lean)
	_node.transform = Transform3D(b, Vector3(0, _vis_y - _sink + 0.12 * sin(_tilt), 0))
	if _anim:
		var nm := "Idle"
		var sp := 1.0
		if _air > 0.18:
			nm = "Run"
			sp = 0.12
		elif speed > 2.5:
			nm = "Run"
			sp = speed / _run_v
		elif speed > 0.15:
			nm = "Walk"
			sp = speed / _walk_v
		if nm != _cur and _anim.has_animation(nm):
			_anim.play(nm, 0.22)
			_cur = nm
		_anim.speed_scale = clampf(sp, 0.05, 2.2)
		_anim.advance(dt)
	# Schritte: halber Schrittzyklus je Auftritt
	if is_on_floor() and speed > 0.4:
		_stride += speed * dt
		var l := 1.02 if speed > 2.5 else 0.68
		if _stride > l:
			_stride = fmod(_stride, l)
			_step_sound(clampf(speed / V_RUN, 0.3, 1.0))
	else:
		_stride = 0.45


func _step_sound(v: float) -> void:
	var lst: Array = _streams.get(_matter, [])
	if lst.is_empty():
		return
	var p := _snd[_snd_i % _snd.size()]
	_snd_i += 1
	p.stream = lst[_rng.randi() % lst.size()]
	p.volume_db = linear_to_db(0.35 + 0.5 * v)
	p.pitch_scale = _rng.randf_range(0.92, 1.08)
	p.play()
