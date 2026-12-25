class_name DamageWreck
extends RigidBody3D
## Fahrzeug nach einem Zusammenstoß: Verkehrsauto, geparktes Auto oder Bus als freier Physikkörper. Steht auf vier
## gefederten Rädern mit Seitenhalt, statt als Kasten über die Straße zu rutschen: es rollt aus, dreht sich ein und kippt
## nur, wenn es wirklich Grund dazu hat. Weitere Stöße gegen Wände und andere Fahrzeuge laufen wie beim Spielerwagen.

const MU := 0.82
const SAG := 0.055                 # Einfederung im Stand (m)
const DROOP := 0.10                # Ausfederweg

var damage: CarDamage
var model: Node3D
var model_file := ""               # CarDamage sucht darüber die Schadensfassung
var made := {}                     # Rückgabe von CarModel.make_ai, für Leuchten
var wheels := {}                   # k -> {"p": Ort, "r": Halbmesser, "node": Node3D, "b": Basis, "ang": float, "on": bool}
var brake := 0.45                  # Anteil blockierter Räder: Schreckbremsung, geparkt 1.0
var alarm := 0.0                   # s Rest der Alarmanlage
var _v := Vector3.ZERO
var _w := Vector3.ZERO
var _cd := {}
var _events: Array = []            # Stöße gegen Fahrzeuge, die nach dem Physikschritt abgearbeitet werden
var _t := 0.0
var _horn: AudioStreamPlayer3D
var _rest := 0.0                   # s, die der Wagen schon stillsteht


## model muss schon Kind dieses Knotens sein. size: Kollisionsmaß wie beim fahrenden Auto
func setup(p_model: Node3D, size: Vector3, z_off: float, p_mass: float, file: String) -> void:
	model = p_model
	model_file = file
	mass = p_mass
	collision_layer = 4
	collision_mask = 1 | 2 | 4
	linear_damp = 0.05
	angular_damp = 0.4
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, 0.52 if size.y < 2.2 else 0.95, z_off)
	contact_monitor = true
	max_contacts_reported = 6
	inertia = Vector3(size.z * size.z + size.y * size.y, size.z * size.z + size.x * size.x, size.x * size.x + size.y * size.y) * mass / 12.0
	var pm := PhysicsMaterial.new()
	pm.friction = 0.55
	pm.bounce = 0.02
	physics_material_override = pm
	# unten bleibt Luft für die Räder, oben schmaler: so liegt ein umgekippter Wagen auf dem Dach und nicht auf einer Kante
	var h := size.y + 0.35 - 0.24
	_box(Vector3(size.x, h * 0.55, size.z), Vector3(0, 0.24 + h * 0.275, z_off))
	_box(Vector3(size.x * 0.82, h * 0.45, size.z * (0.60 if size.y < 1.7 else 0.94)), Vector3(0, 0.24 + h * 0.775, z_off + (0.2 if size.y < 1.7 else 0.0)))
	for k in ["FL", "FR", "RL", "RR"]:
		var n := model.find_child("Wheel_" + k, true, false) as Node3D
		var p := Vector3(size.x * (-0.42 if k.ends_with("L") else 0.42), 0.32, size.z * (-0.30 if k.begins_with("F") else 0.30) + z_off)
		if n != null:
			p = global_transform.affine_inverse() * n.global_position if is_inside_tree() else n.position
		wheels[k] = {"p": p, "r": clampf(p.y, 0.24, 0.55), "node": n, "b": n.transform.basis if n != null else Basis(), "p0": n.position if n != null else p, "ang": 0.0, "on": false, "v": 0.0, "up": 0.0}


## Vorhandenen Wrackkörper (parked_cars.gd) gegen diesen tauschen: gleiche Lage und Bewegung, Schaden an der Stelle, an
## der das stoßende Fahrzeug gerade anliegt
static func take(old: RigidBody3D, p_made: Dictionary, file: String, size: Vector3, p_alarm: float) -> void:
	var root: Node3D = p_made["root"]
	var t0 := Time.get_ticks_usec()
	var w := DamageWreck.new()
	w.name = old.name
	w.physics_interpolation_mode = old.physics_interpolation_mode
	old.get_parent().add_child(w)
	w.global_transform = old.global_transform
	root.reparent(w, true)
	w.made = p_made
	w.brake = 1.0
	w.setup(root, Vector3(size.x, size.y - 0.35, size.z), 0.0, old.mass, file)
	w.linear_velocity = old.linear_velocity
	w.angular_velocity = old.angular_velocity
	w.damage = CarDamage.new()
	w.damage.setup(w, root, {})
	w.alarm = p_alarm
	old.collision_layer = 0
	old.collision_mask = 0
	old.queue_free()
	w.damage._time("tausch", t0)
	w._first_dent(w.linear_velocity)
	w.damage._time("erste Beule", t0)


## Berührstelle suchen und eindrücken. dv = Geschwindigkeit, die das stehende Auto bekommen hat
func _first_dent(dv: Vector3) -> void:
	var q := PhysicsShapeQueryParameters3D.new()
	var bs := BoxShape3D.new()
	var cs := find_children("*", "CollisionShape3D", false, false)[0] as CollisionShape3D
	bs.size = (cs.shape as BoxShape3D).size + Vector3(0.5, 0.2, 0.5)
	q.shape = bs
	q.transform = global_transform * cs.transform
	q.collision_mask = 2 | 4
	q.exclude = [get_rid()]
	var m1 := 1500.0
	var rub := Color(0.42, 0.41, 0.39)
	for h in get_world_3d().direct_space_state.intersect_shape(q, 4):
		var b := h["collider"] as RigidBody3D
		if b != null and b.collision_layer != 0:
			m1 = b.mass
			rub = CarDamage.paint_of(b)
	var at := global_position - dv.normalized() * 1.2 + Vector3.UP * 0.6
	var pts := get_world_3d().direct_space_state.collide_shape(q, 8)
	if pts.size() >= 2:
		at = Vector3.ZERO
		for p in pts:
			at += p
		at /= pts.size()
	var mr := CarDamage.noted(at, mass * m1 / (mass + m1))
	var inv := global_transform.affine_inverse()
	damage.strike(inv * at, inv.basis * dv, dv.length() * mass / (1.15 * mr), mr, rub)


func _box(s: Vector3, p: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = s
	cs.shape = bs
	cs.position = p
	add_child(cs)


func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	# Kräfte halten einen Körper wach. Ein stehendes Wrack würde sonst endlos gerechnet und am Hang langsam wegkriechen
	if state.linear_velocity.length() < 0.05 and state.angular_velocity.length() < 0.05 and (damage == null or damage.crush == null):
		_rest += state.step
		if _rest > 1.0:
			_rest = 0.0
			state.linear_velocity = Vector3.ZERO
			state.angular_velocity = Vector3.ZERO
			state.sleeping = true
			return
	else:
		_rest = 0.0
	_susp(state)
	for i in state.get_contact_count():
		var n := state.get_contact_local_normal(i)
		if absf(n.y) > 0.6:
			continue
		if damage == null:
			continue
		var col := state.get_contact_collider_object(i)
		var cp := state.get_contact_local_position(i)
		if n.dot(state.transform * center_of_mass - cp) < 0.0:
			n = -n
		# AnimatableBody3D (Verkehrsautos, Bahnen) ist auch ein StaticBody3D, deshalb zuerst prüfen. Bäume haben keinen Knoten
		if col is AICar or col is RigidBody3D or (col != null and (col as Node).has_meta("parked_owner")):
			_vehicle(state, i, col)
		elif col is AnimatableBody3D:
			_tram(state, i, col as AnimatableBody3D, cp, n)
		elif not damage.busy():
			damage.contact(cp, n, _v, _w)
	_v = state.linear_velocity
	_w = state.angular_velocity


func _susp(state: PhysicsDirectBodyState3D) -> void:
	var space := state.get_space_state()
	var xf := state.transform
	var up := xf.basis.y
	if up.y < 0.25:
		for k in wheels:
			wheels[k]["on"] = false
		return
	var share := mass * 0.25
	var spring := share * 9.81 / SAG
	var damp := 2.0 * 0.45 * sqrt(spring * share)
	var q := PhysicsRayQueryParameters3D.new()
	q.collision_mask = 1
	q.exclude = [get_rid()]
	var com := xf * center_of_mass
	for k in wheels:
		var w: Dictionary = wheels[k]
		if damage != null and bool(damage.wheel_lost[k]):
			w["on"] = false
			continue
		var r: float = w["r"]
		if damage != null:
			r -= damage.flat_drop(k)
		var c := xf * (w["p"] as Vector3)
		q.from = c + up * 0.30
		q.to = c - up * (r + 0.10)
		var hit := space.intersect_ray(q)
		w["on"] = not hit.is_empty()
		if hit.is_empty():
			w["up"] = -DROOP
			continue
		var gp: Vector3 = hit["position"]
		var gn: Vector3 = hit["normal"]
		var x := r + SAG - (c - gp).dot(up)
		w["up"] = clampf(x - SAG, -DROOP, 0.09)          # Federweg gegenüber dem Stand, damit das Rad im Bild auf der Straße bleibt
		var rel := gp - com
		var v := state.linear_velocity + state.angular_velocity.cross(rel)
		var fz := clampf(spring * x - damp * v.dot(up), 0.0, share * 60.0)
		var f := gn * fz
		var side := (xf.basis.x - gn * xf.basis.x.dot(gn)).normalized()
		var fwd := gn.cross(side)
		var vs := v.dot(side)
		var vf := v.dot(fwd)
		var flat: float = damage.mech.tyre[k] if damage != null else 0.0
		var lock := clampf(brake + 0.5 * flat + (0.6 * float(damage.wheel_dmg[k]) if damage != null else 0.0), 0.0, 1.0)
		var top := MU * fz
		# im Stand hält die Haftung den Wagen am Hang, der Anteil der Schwerkraft wird dafür direkt ausgeglichen
		var hold := lock if absf(vf) > 1.0 else 1.0
		var want := Vector2(9.81 * side.y - vs / state.step * 0.6, 9.81 * fwd.y * hold - vf * lock / state.step * 0.6) * share
		if want.length() > top:
			want = want.normalized() * top
		f += side * want.x + fwd * want.y - fwd * clampf(vf * 40.0, -0.015 * fz, 0.015 * fz)
		state.apply_force(f, rel + com - xf.origin)
		w["v"] = vf * (1.0 - lock)


## Stoß gegen ein anderes Fahrzeug. Verkehrs- und geparkte Autos sind für den Löser unbeweglich, ihr Anteil wird hier nach
## Impulserhaltung verrechnet (wie PlayerCar._vehicle_contact); zwischen freien Körpern rechnet der Löser selbst.
func _vehicle(state: PhysicsDirectBodyState3D, i: int, col: Object) -> void:
	var key := col.get_instance_id()
	var now := Time.get_ticks_msec()
	if int(_cd.get(key, 0)) > now:
		return
	var other := col as Node3D
	var ov := Vector3.ZERO
	var m2 := 1250.0
	var shape: Node = null
	if col is AICar:
		ov = (col as AICar).velocity()
		m2 = (col as AICar).mass_kg()
	elif col is RigidBody3D:
		ov = (col as RigidBody3D).linear_velocity
		m2 = (col as RigidBody3D).mass
		if ((col as RigidBody3D).collision_layer & 4) == 0 and not (col is PlayerCar):
			return
	else:
		var body := col as CollisionObject3D
		shape = body.shape_owner_get_owner(body.shape_find_owner(state.get_contact_collider_shape(i))) as Node
	var op := (shape as Node3D).global_position if shape is Node3D else other.global_position
	var p := CarDamage.push(state, i, self, _v, _w, op, ov, m2)
	if p.is_empty() or p["v"] < 0.8:
		return
	_cd[key] = now + 400
	var j: float = 1.12 * float(p["m"]) * float(p["v"])
	if not (col is RigidBody3D):
		CarDamage.bounce(state, self, _v, _w, p, j)
	_events.append([col, shape, p["at"], p["n"], p["v"], p["m"], -(p["n"] as Vector3) * j / m2, m2, ov, op])


## Stoß mit einer Bahn: sie weicht nicht aus, die Bewegung rechnet der Löser, hier entsteht das Blech auf beiden Seiten
func _tram(state: PhysicsDirectBodyState3D, i: int, tram: AnimatableBody3D, cp: Vector3, n: Vector3) -> void:
	var key := tram.get_instance_id()
	var now := Time.get_ticks_msec()
	n.y = 0.0
	if int(_cd.get(key, 0)) > now or n.length() < 0.3:
		return
	n = n.normalized()
	var closing := (state.get_contact_collider_velocity_at_position(i) - _v).dot(n)
	if closing < CarDamage.MIN_SPEED:
		return
	_cd[key] = now + 400
	_events.append([tram, null, cp, n, closing, mass, Vector3.ZERO, INF, Vector3.ZERO, Vector3.ZERO])


## Fährt der Wagen weiter, übernimmt ihn wieder das Verkehrsskript: Räder in die Ausgangslage
func _exit_tree() -> void:
	for k in wheels:
		var n: Variant = wheels[k]["node"]
		if is_instance_valid(n):
			(n as Node3D).position.y -= float(wheels[k]["up"])
		wheels[k]["up"] = 0.0


func _physics_process(delta: float) -> void:
	if damage == null:
		return
	if not sleeping:
		Breakables.check(self, delta)
	if global_transform.basis.y.y < 0.4 and not sleeping and not damage._ready:      # danach meldet es der eigene Takt
		damage.tumble()
	damage.resolve()
	while not _events.is_empty():
		var e: Array = _events.pop_front()
		if not is_instance_valid(e[0]):
			continue
		var inv := global_transform.affine_inverse()
		damage.strike(inv * (e[2] as Vector3), inv.basis * (e[3] as Vector3), e[4], e[5], CarDamage.paint_of(e[0]), CarDamage.hard_of(e[0]))
		if e[0] is AnimatableBody3D and not (e[0] is AICar):
			var b := (e[0] as Node3D).global_transform
			CarDamage.of_tram(e[0]).strike(b.affine_inverse() * (e[2] as Vector3), b.basis.inverse() * -(e[3] as Vector3), e[4], mass, CarDamage.paint_of(self))
			continue
		var dv: Vector3 = e[6]
		var m2: float = e[7]
		var w_y := ((e[2] as Vector3) - (e[9] as Vector3)).cross(dv * m2).y / (m2 * (4.5 * 4.5 + 1.8 * 1.8) / 12.0)
		CarDamage.note(e[2], e[5])
		if e[0] is AICar:
			(e[0] as AICar).player_impact(dv, w_y, e[2], e[3])
		elif e[1] != null and (e[0] as Node).has_meta("parked_owner"):
			var o: Object = (e[0] as Node).get_meta("parked_owner")
			if o != null and o.has_method("knock"):
				o.call_deferred("knock", e[1], (e[8] as Vector3) + dv, w_y)


func _process(delta: float) -> void:
	_t += delta
	for k in wheels:
		var w: Dictionary = wheels[k]
		var n := w["node"] as Node3D
		if n == null or not is_instance_valid(n):
			continue
		var gone: bool = damage != null and bool(damage.wheel_lost[k])
		n.visible = not gone
		if gone:
			continue
		w["ang"] = fmod(float(w["ang"]) + float(w["v"]) / float(w["r"]) * delta, TAU)
		n.position = (w["p0"] as Vector3) + Vector3(0, w["up"], 0)
		n.transform.basis = Basis(Vector3.RIGHT, -float(w["ang"])) * (w["b"] as Basis)
		if damage != null:
			damage.pose_wheel(k, n)
	if alarm > 0.0:
		_alarm(delta)


## Alarmanlage eines geparkten Autos: Warnblinker und Hupe im Takt
func _alarm(delta: float) -> void:
	alarm = maxf(alarm - delta, 0.0)
	var on := fmod(_t, 0.8) < 0.4 and alarm > 0.0
	if not made.is_empty():
		CarModel.set_lights(made, 0.0, 0.0, 2.0 if on else 0.0, 0.0, 0.0)
	if _horn == null:
		var st := load("res://assets/audio/car/horn_loop.ogg") as AudioStreamOggVorbis
		if st == null:
			return
		st = st.duplicate() as AudioStreamOggVorbis
		st.loop = true
		_horn = AudioStreamPlayer3D.new()
		_horn.stream = st
		_horn.bus = GameSettings.VEHICLE_BUS
		_horn.unit_size = 6.0
		_horn.max_distance = 120.0
		_horn.pitch_scale = 1.12
		add_child(_horn)
		_horn.position = Vector3(0, 0.6, -1.6)
	if on and not _horn.playing:
		_horn.play()
	elif not on and _horn.playing:
		_horn.stop()
