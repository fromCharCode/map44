class_name CamRig
extends Node3D
## Kamera: Verfolger (nah/fern), Motorhaube, Stoßstange; Rechter Stick = umschauen.

var cam: Camera3D
var target: PlayerCar
var mode := 0                      # 0 nah, 1 fern, 2 Cockpit, 3 Stoßstange
var cam_yaw := 0.0
var look_yaw := 0.0
var look_pitch := 0.0
var _mouse_t := 0.0             # Zeit seit der letzten Mausbewegung (Maus/Trackpad-Umsehen)
var shake := 0.0
var _pos := Vector3.ZERO
var _off := Vector3.ZERO           # geglätteter Versatz Kamera <- Auto (Feder im mitbewegten System)
var _started := false
var _fov := 50.0
var _v_prev := 0.0
var _acc_s := 0.0                  # geglättete Längsbeschleunigung
var _t := 0.0
var _noise := FastNoiseLite.new()
var shake_scale := 1.0             # Entwickler: 0 = Rütteln aus (DriveBench --noshake)
var last_shake := 0.0              # Messwerte für DriveBench
var last_hit := false

const MODE_NAMES := ["Verfolger", "Verfolger weit", "Cockpit", "Stoßstange"]
const COCKPIT_FOV := 60.0                   # senkrechter Bildwinkel der Fahrerperspektive
const COCKPIT_PITCH := deg_to_rad(-6.0)     # Grundneigung des Blicks (Instrumente und Lenkradkranz im Bild)
var _head := Vector3.ZERO                   # Kopfversatz durch Beschleunigungen (Fahrzeugkoordinaten)
var _head_yaw := 0.0                        # Blick in die Kurve


func setup(t: PlayerCar) -> void:
	target = t
	cam = Camera3D.new()
	cam.name = "Camera"
	cam.near = 0.08
	cam.far = 4000.0
	cam.fov = 50.0
	cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(cam)
	cam.make_current()
	_noise.seed = 77
	_noise.frequency = 1.0


func cycle_mode() -> void:
	mode = (mode + 1) % 4
	_started = false


## --- Zu Fuß ---
## Dieselbe Kamera folgt der Figur (Verkehr, Detailstufen und Klang kennen nur diese eine). Beim Ein- und Aussteigen gleitet sie
## in 0,7 s von einem Stand zum anderen.
var walker: Walker
var walk_mode := 0                 # 0 hinter der Figur, 1 weiter weg, 2 aus den Augen
const WALK_NAMES := ["Zu Fuß", "Zu Fuß weit", "Ich-Ansicht"]
var walk_yaw := 0.0
var walk_pitch := -0.12
var _walk_d := 3.0
var _glide := 0.0
var _glide_from := Transform3D()
var _glide_fov := 50.0
var _ball: SphereShape3D


func board(w: Walker) -> void:
	## w = Figur, der die Kamera folgen soll, null = zurück zum Wagen
	_glide = 1.0
	_glide_from = cam.global_transform
	_glide_fov = cam.fov
	walker = w
	_started = false
	look_yaw = 0.0
	look_pitch = 0.0
	if w:
		walk_yaw = w.facing()
		walk_pitch = -0.12
		if target.cockpit:
			target.cockpit.set_active(false)


## --- Als Fahrgast (mitfahrt.gd) ---
## Blick vom Platz im Fahrzeug, von außen im Kreis darum herum oder vorn hinaus. Solange jemand mitfährt, läuft die Kamera nach allen
## Fahrzeugen: Bergbahnwagen und Schiffe setzen ihren Ort je Bild, sonst hinge der Blick ein Bild hinterher und der Innenraum zitterte.
var fahrt: Mitfahrt
var _ride_d := 12.0


func ride(m: Mitfahrt) -> void:
	_glide = 1.0
	_glide_from = cam.global_transform
	_glide_fov = cam.fov
	fahrt = m
	process_priority = 10 if m else 0
	_ride_d = 3.0
	if m == null and walker:
		walk_yaw = walker.facing()
		walk_pitch = -0.08


func _ride_cam(delta: float) -> void:
	var lx := Input.get_axis("look_left", "look_right")
	var ly := Input.get_axis("look_down", "look_up")
	fahrt.umsehen(-lx * absf(lx) * 3.0 * delta, ly * absf(ly) * 2.0 * delta)
	var back := PI if Input.is_action_pressed("look_back") else 0.0
	if fahrt.sicht == Mitfahrt.AUSSEN:
		var m := fahrt.mitte()
		var x: Transform3D = m[0]
		var f := -x.basis.z
		var rot := Basis(Vector3.UP, atan2(-f.x, -f.z) + fahrt.gier_aussen + back) * Basis(Vector3.RIGHT, fahrt.nick_aussen)
		if _ball == null:
			_ball = SphereShape3D.new()
			_ball.radius = 0.18
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = _ball
		q.collision_mask = 1
		q.transform = Transform3D(Basis(), x.origin)
		q.motion = rot.z * float(m[1])
		var free := float(m[1]) * get_world_3d().direct_space_state.cast_motion(q)[0]
		_ride_d = minf(free, lerpf(_ride_d, free, 1.0 - exp(-5.0 * delta)))
		cam.global_transform = Transform3D(rot, x.origin + rot.z * maxf(_ride_d, 0.5))
	else:
		var a := fahrt.auge(back)
		cam.global_transform = Transform3D(a.basis * Basis(Vector3.UP, back) * Basis(Vector3.RIGHT, fahrt.nick), a.origin)
	# Karte und Richtungspfeil fragen nach dem Blick der Figur
	var v := -cam.global_basis.z
	walk_yaw = atan2(-v.x, -v.z)
	walker.cam_yaw = walk_yaw
	cam.near = 0.05
	cam.fov = 60.0 if fahrt.sicht == Mitfahrt.AUSSEN else 66.0


func mode_name() -> String:
	if fahrt:
		return Mitfahrt.SICHTEN[fahrt.sicht]
	return WALK_NAMES[walk_mode] if walker else MODE_NAMES[mode]


func _walk_cam(delta: float) -> void:
	var lx := Input.get_axis("look_left", "look_right")
	var ly := Input.get_axis("look_down", "look_up")
	walk_yaw = wrapf(walk_yaw - lx * absf(lx) * 3.0 * delta, -PI, PI)
	walk_pitch = clampf(walk_pitch + ly * absf(ly) * 2.0 * delta, -1.3, 1.2)
	walker.cam_yaw = walk_yaw
	var yaw := walk_yaw + (PI if Input.is_action_pressed("look_back") else 0.0)
	var eye := walker.eye()
	var rot := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, walk_pitch)
	shake = maxf(shake, walker.kick)
	walker.kick = 0.0
	var pos := eye
	if walk_mode < 2:
		# leicht über der rechten Schulter; eine Kugel tastet den Weg ab, damit die Kamera nicht in Wände taucht
		var want := 3.5 if walk_mode == 0 else 5.8
		var pivot := eye + Vector3(0, 0.12, 0) + rot.x * 0.32
		var dir := rot.z
		if _ball == null:
			_ball = SphereShape3D.new()
			_ball.radius = 0.18
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = _ball
		q.collision_mask = 1 | 4
		q.transform = Transform3D(Basis(), eye)
		q.motion = pivot - eye
		var space := get_world_3d().direct_space_state
		pivot = eye + (pivot - eye) * space.cast_motion(q)[0]
		q.transform.origin = pivot
		q.motion = dir * want
		var free := want * space.cast_motion(q)[0]
		# Hindernis: sofort heran, danach gemächlich zurück
		_walk_d = minf(free, lerpf(_walk_d, free, 1.0 - exp(-5.0 * delta)))
		pos = pivot + dir * maxf(_walk_d, 0.15)
		last_hit = free < want - 0.05
	# Steht eine Wand im Rücken, rückt die Kamera bis an den Hinterkopf: dann lieber freie Sicht
	walker.set_ghost(walk_mode == 2 or _walk_d < 0.75)
	_t += delta
	shake = maxf(shake - delta * 0.6, 0.0)
	cam.global_transform = Transform3D(rot, pos)
	if shake > 0.001:
		cam.rotate_object_local(Vector3.RIGHT, _noise.get_noise_2d(_t * 10.0, 0.0) * shake * 2.0)
		cam.rotate_object_local(Vector3.BACK, _noise.get_noise_2d(0.0, _t * 9.0) * shake * 1.5)
	cam.near = 0.05
	cam.fov = 60.0


func _glide_step(delta: float) -> void:
	if _glide <= 0.0:
		return
	_glide = maxf(_glide - delta / 0.7, 0.0)
	var k := smoothstep(0.0, 1.0, _glide)
	cam.global_transform = cam.global_transform.interpolate_with(_glide_from, k)
	cam.fov = lerpf(cam.fov, _glide_fov, k)


func _process(delta: float) -> void:
	if target == null:
		return
	if walker:
		if fahrt:
			_ride_cam(delta)
		else:
			_walk_cam(delta)
		_glide_step(delta)
		return
	var xf := target.get_global_transform_interpolated()
	var fwd := -xf.basis.z
	var heading := atan2(-fwd.x, -fwd.z)
	var vel := target.linear_velocity
	var spd := vel.length()
	var vel_h := Vector2(vel.x, vel.z)
	var want_yaw := heading
	if spd > 5.0 and vel_h.length() > 3.0 and target.speed > 0.0:
		var vyaw := atan2(-vel.x, -vel.z)
		want_yaw = heading + clampf(wrapf(vyaw - heading, -PI, PI), -0.6, 0.6) * 0.55
	if not _started:
		cam_yaw = heading
	cam_yaw = lerp_angle(cam_yaw, want_yaw, 1.0 - exp(-4.2 * delta))

	# Rechter Stick / Maus-ähnliches Umschauen mit Rückkehr
	var lx := Input.get_axis("look_left", "look_right")
	var ly := Input.get_axis("look_down", "look_up")
	_mouse_t += delta
	if absf(lx) > 0.01 or absf(ly) > 0.01:
		look_yaw -= lx * 2.4 * delta
		look_pitch = clampf(look_pitch + ly * 1.6 * delta, -0.5, 0.7)
	elif _mouse_t < 1.2:
		pass                       # Maus/Trackpad: Blick kurz halten, dann zurück
	else:
		look_yaw = lerpf(look_yaw, 0.0, 1.0 - exp(-3.0 * delta))
		look_pitch = lerpf(look_pitch, 0.0, 1.0 - exp(-3.0 * delta))
	look_yaw = clampf(look_yaw, -PI, PI)
	var back := PI if Input.is_action_pressed("look_back") else 0.0

	# senkrechter Bildwinkel: 50° (≈ 80° waagrecht bei 16:9) wirkt wie mit dem Auge – mit 62° (94° waagrecht) wirkten
	# entfernte Gebäude deutlich zu weit weg (Hochhaus Pirnaischer Platz vom Postplatz aus). Beim Fahren bis +14°.
	var want_fov := 50.0 + clampf(spd * 0.16, 0.0, 14.0)
	_fov = lerpf(_fov, want_fov, 1.0 - exp(-3.0 * delta))
	# Längsbeschleunigung (für Kamera-Trägheit) und Rütteln (Pflaster, hohe Geschwindigkeit)
	_t += delta
	var a_long := (target.speed - _v_prev) / maxf(delta, 0.001)
	_v_prev = target.speed
	_acc_s = lerpf(_acc_s, clampf(a_long, -12.0, 12.0), 1.0 - exp(-4.0 * delta))
	if target.cam_kick > 0.0:
		shake = maxf(shake, clampf(target.cam_kick * 0.006, 0.0, 0.06))
		target.cam_kick = 0.0
	# Nur Aufprall-Stöße rütteln die Kamera (kurz, abklingend, ~10 Hz). Kein Dauerrütteln bei Fahrt: das wirkte
	# als Bildvibrieren (gemessen: 70× mehr Winkelzittern als die Fahrt selbst).
	var shake_amp := shake
	shake = maxf(shake - delta * 2.0, 0.0)
	shake_amp *= shake_scale
	last_shake = shake_amp

	match mode:
		0, 1:
			# GTA-artige Verfolgerkamera: Abstand federt mit (Beschleunigen = Kamera bleibt zurück, Bremsen = sie
			# holt auf), bei Tempo etwas weiter weg und tiefer; geglättet wird der Versatz im mitbewegten System,
			# damit die Kamera bei konstanter Fahrt nicht geschwindigkeitsabhängig nachhinkt.
			var dist := (7.6 if mode == 0 else 11.0) + clampf(spd * 0.022, 0.0, 1.1) + clampf(_acc_s * 0.07, -0.45, 0.55)
			var height := (2.1 if mode == 0 else 3.2) - clampf(spd * 0.005, 0.0, 0.22)
			var yaw := cam_yaw + look_yaw + back
			var dir := Vector3(-sin(yaw), 0, -cos(yaw))
			var anchor := xf.origin + Vector3(0, 1.25, 0)
			var want_off := -dir * dist + Vector3(0, height - 1.25 + look_pitch * 3.0, 0)
			if not _started:
				_off = want_off
				_started = true
			_off = _off.lerp(want_off, 1.0 - exp(-7.0 * delta))
			var desired := anchor + _off
			# Kollisionsprüfung zur Kamera
			var space := get_world_3d().direct_space_state
			var q := PhysicsRayQueryParameters3D.create(anchor, desired, 1)
			var hit := space.intersect_ray(q)
			last_hit = not hit.is_empty()
			if hit:
				desired = hit["position"] + (anchor - desired).normalized() * 0.35
			_pos = desired
			cam.global_position = _pos
			var look_at := xf.origin + Vector3(0, 1.05, 0) + dir * 3.5
			cam.look_at(look_at, Vector3.UP)
			if shake_amp > 0.0001:
				var nx := _noise.get_noise_2d(_t * 10.0, 0.0)
				var ny := _noise.get_noise_2d(0.0, _t * 12.0 + 50.0)
				cam.rotate_object_local(Vector3.RIGHT, nx * shake_amp * 2.2)
				cam.rotate_object_local(Vector3.UP, ny * shake_amp * 1.4)
		2:
			# Fahrerperspektive: Augpunkt des Cockpits, dezente Kopfbewegung mit den Fahrzeugbeschleunigungen
			# (Bremsen: nach vorn, Beschleunigen: in den Sitz, Kurve: nach außen), Blick wandert leicht in die Kurve.
			var eye := target.cockpit.eye if target.cockpit else Vector3(-0.36, 1.2, -0.15)
			var yaw_rate := target.angular_velocity.dot(xf.basis.y)
			var a_lat := clampf(target.speed * yaw_rate, -10.0, 10.0)          # + = Linkskurve
			var k := 1.0 - exp(-5.0 * delta)
			if not _started:
				_head = Vector3.ZERO
				_head_yaw = 0.0
			_head = _head.lerp(Vector3(clampf(a_lat * 0.0032, -0.03, 0.03), -absf(_acc_s) * 0.0006, clampf(_acc_s * 0.0042, -0.045, 0.03)), k)
			_head_yaw = lerpf(_head_yaw, clampf(yaw_rate * 0.16, -0.13, 0.13) * clampf(absf(target.speed) / 6.0, 0.0, 1.0), 1.0 - exp(-3.0 * delta))
			var yaw_off := look_yaw + back
			# Umsehen: der Kopf dreht sich nicht um einen Punkt – beim Blick nach rechts/hinten zur Wagenmitte lehnen
			var turn := (1.0 - cos(yaw_off)) * 0.5                               # 0 = vorn, 1 = hinten
			var side := 1.0 if yaw_off <= 0.0 else lerpf(0.25, 1.0, smoothstep(0.6, 0.95, turn))
			var lean := Vector3(0.17 * turn * side, 0.0, -0.05 * turn)
			cam.global_position = xf * (eye + _head + lean)
			var fwd_w := 1.0 - turn
			var b := xf.basis * Basis(Vector3.UP, yaw_off + _head_yaw * fwd_w) * Basis(Vector3.RIGHT, look_pitch + COCKPIT_PITCH * fwd_w) * Basis(Vector3.BACK, -a_lat * 0.0022 * fwd_w)
			cam.global_transform.basis = b
			cam.near = 0.05
		3:
			var bp := xf * Vector3(0, 0.62, -2.5)
			cam.global_position = bp
			cam.global_transform.basis = xf.basis * Basis(Vector3.UP, look_yaw + back)
	if mode != 2:
		cam.near = 0.1
	cam.fov = _fov if mode != 2 else COCKPIT_FOV
	if target.cockpit:
		target.cockpit.set_active(mode == 2)
	_started = true
	_glide_step(delta)


func _unhandled_input(event: InputEvent) -> void:
	# Maus bzw. rechtes Trackpad des Steam Controllers (Desktop-Modus): umsehen
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and not get_tree().paused:
		var rel: Vector2 = (event as InputEventMouseMotion).relative
		if fahrt:
			fahrt.umsehen(-rel.x * 0.0032, -rel.y * 0.0026)
			return
		if walker:
			walk_yaw = wrapf(walk_yaw - rel.x * 0.0032, -PI, PI)
			walk_pitch = clampf(walk_pitch - rel.y * 0.0026, -1.3, 1.2)
			return
		look_yaw = clampf(look_yaw - rel.x * 0.004, -PI, PI)
		look_pitch = clampf(look_pitch - rel.y * 0.003, -0.5, 0.7)
		_mouse_t = 0.0
