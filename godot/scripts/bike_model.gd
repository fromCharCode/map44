class_name BikeModel
extends RefCounted
## Fahrräder mit Person (tools/blender/rad_build.py, tools/bikes/bau.py): laden, Werkstoffe setzen, Räder, Lenkung und Tritt bewegen.
##
##   var d := BikeModel.make("rad_touren", rng)
##   add_child(d.root)
##   BikeModel.roll(d, weg, tempo)           # je Bild: zurückgelegter Weg (m) und Tempo (m/s)
##   BikeModel.steer(d, einschlag)           # Lenkeinschlag (rad), positiv nach links, bis etwa 0,44
##   BikeModel.ride(d, BikeModel.RIDE, tempo)   # Ride tritt im Takt des Tempos, Coast rollt, Stand steht mit dem linken Fuß am Boden

const DIR := "res://assets/models/bikes/"
const NAMES := ["rad_stadt", "rad_touren", "rad_trapez"]
const RIDE := "Ride"
const COAST := "Coast"
const STAND := "Stand"
const BLEND := 0.35                      # Übergang zwischen zwei Bewegungen (s)
const PAINTS := [Color(0.05, 0.05, 0.055), Color(0.10, 0.11, 0.12), Color(0.12, 0.17, 0.27), Color(0.18, 0.35, 0.29), Color(0.48, 0.10, 0.09), Color(0.49, 0.54, 0.58),
	Color(0.74, 0.74, 0.71), Color(0.20, 0.36, 0.48), Color(0.62, 0.54, 0.38), Color(0.35, 0.13, 0.20)]
const HELMETS := [Color(0.07, 0.07, 0.08), Color(0.78, 0.78, 0.76), Color(0.20, 0.27, 0.36), Color(0.55, 0.58, 0.60), Color(0.66, 0.72, 0.20), Color(0.55, 0.13, 0.11)]
static var _spokes: ShaderMaterial


static func spoke_material() -> ShaderMaterial:
	if _spokes == null:
		_spokes = ShaderMaterial.new()
		_spokes.resource_name = "Spokes"
		_spokes.shader = load("res://shaders/bike_spokes.gdshader")
	return _spokes


static func _lin(c: Color) -> Vector3:
	c = c.srgb_to_linear()
	return Vector3(c.r, c.g, c.b)


## Rückgabe: {root, fork, wheel_f, wheel_r, anim, rider, lights, meshes, dev (m je Kurbelumdrehung), r (Radhalbmesser)}
static func make(file: String, rng: RandomNumberGenerator, paint := Color(-1, 0, 0)) -> Dictionary:
	return dress((load(DIR + file + ".glb") as PackedScene).instantiate() as Node3D, rng, paint)


## Werkstoffe und Sichtweiten eines frisch geladenen Modells
static func dress(root: Node3D, rng: RandomNumberGenerator, paint := Color(-1, 0, 0)) -> Dictionary:
	if paint.r < 0.0:
		paint = PAINTS[rng.randi() % PAINTS.size()]
	var bike := root.find_child("Bike", true, false)       # die Wurzel der Szene heißt nach der Datei
	var ex: Dictionary = bike.get_meta("extras", {}) if bike else {}
	var helmet: Color = HELMETS[rng.randi() % HELMETS.size()]
	var num := rng.randf()
	var mats := Peds.mats_of(root)
	var lights: Array = []
	var riders: Array[MeshInstance3D] = []
	var far := root.find_child("Far", true, false) as MeshInstance3D
	var far_rider := root.find_child("Far_Rider", true, false) as MeshInstance3D
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var nm := String(mi.name)
		if String(mi.mesh.surface_get_material(0).resource_name).begins_with("Ped"):
			if nm == "Far_Rider":
				for i in mi.mesh.get_surface_count():
					mi.set_surface_override_material(i, mats[mini(i, 1)])
				mi.visibility_range_begin = CarModel.FAR_DIST
			else:
				Peds.fit(mi, mats)
				# ab FAR_DIST gilt das Fernmodell, die gröbste Stufe der Figur entfällt
				mi.visible = not nm.ends_with("_min")
				if far_rider != null:
					CarModel.near_of(mi, far_rider)
					if mi.visibility_range_end > CarModel.FAR_DIST:
						mi.visibility_range_end = 0.0
						mi.visibility_range_end_margin = 0.0
				mi.lod_bias = 100.0                  # die Figur hat eigene Stufen
			riders.append(mi)
			continue
		var col := helmet if nm == "Helm" else paint
		if CarModel._dress(mi, func(baked: bool) -> Material: return CarModel._shared_paint(col, baked)) and nm.begins_with("Lights"):
			lights.append(mi)
			mi.lod_bias = 20.0
		for i in mi.mesh.get_surface_count():
			if String(mi.mesh.surface_get_material(i).resource_name) == "Spokes":
				mi.set_surface_override_material(i, spoke_material())
		mi.set_instance_shader_parameter("car_seed", num)
		if nm == "Far":
			mi.visibility_range_begin = CarModel.FAR_DIST
		elif nm != "Shade":
			if far != null:
				CarModel.near_of(mi, far)
			# Rahmen und Lenker vertritt der Schattenkörper; die Laufräder drehen sich mit der Lenkung und werfen selbst
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if nm.begins_with("Wheel") or nm == "Helm" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sh := root.find_child("Shade", true, false) as MeshInstance3D
	if sh != null:
		sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		sh.lod_bias = 20.0
		if far != null:
			CarModel.near_of(sh, far)
	CarModel.gi_receive(root)
	var d := {"root": root, "fork": root.find_child("Fork", true, false), "wheel_f": root.find_child("Wheel_F", true, false), "wheel_r": root.find_child("Wheel_R", true, false),
		"anim": root.find_child("AnimationPlayer", true, false), "rider": null, "lights": lights, "meshes": riders, "dev": float(ex.get("development", 5.0)),
		"r": float(ex.get("wheel_radius", 0.353)), "fork0": Basis.IDENTITY}
	if d.fork != null:
		d.fork0 = (d.fork as Node3D).basis
	var sk := root.find_child("Skeleton3D", true, false) as Skeleton3D
	if sk != null:
		var m := BikeRider.new()
		m.origin = _v3(ex.get("steer_origin", []), Vector3(0, 0.33, -0.52))
		m.axis = _v3(ex.get("steer_axis", []), Vector3(0, 0.94, 0.342)).normalized()
		sk.add_child(m)
		d.rider = m
	var ap := d.anim as AnimationPlayer
	if ap != null:
		for n: String in [RIDE, COAST, STAND]:
			if ap.has_animation(n):
				ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	_colours(d, rng)
	return d


static func _v3(a: Variant, fallback: Vector3) -> Vector3:
	return Vector3(a[0], a[1], a[2]) if a is Array and (a as Array).size() == 3 else fallback


## Kleidung, Haut und Haar aus den Farbreihen der Fußgänger
static func _colours(d: Dictionary, rng: RandomNumberGenerator) -> void:
	var pick := func(l: Array) -> Vector3: return _lin(l[rng.randi() % l.size()])
	var arm := (d.root as Node).find_child("Armature", true, false)
	var ex: Dictionary = arm.get_meta("extras", {}) if arm else {}
	var top: Array = Peds.TOP_VIV if rng.randf() < 0.45 else Peds.TOP         # auf dem Rad etwas farbiger als zu Fuß
	var look := {"c_skin": pick.call(Peds.SKIN), "c_hair": pick.call(Peds.HAIR), "c_top": pick.call(top), "c_bottom": pick.call(Peds.BOTTOM), "c_shoes": pick.call(Peds.SHOES),
		"c_acc": pick.call(Peds.ACC), "c_top2": pick.call(Peds.TOP2), "c_look": Vector4(float(ex.get("height", 1.75)), rng.randf(), float(ex.get("cut", 1.0)), 1.0 if ex.get("kind", "m") == "m" else 0.0)}
	for mi: MeshInstance3D in d.meshes:
		for k: String in look:
			mi.set_instance_shader_parameter(k, look[k])


## Räder rollen. dist = insgesamt zurückgelegter Weg (m), speed (m/s) verwischt die Speichen
static func roll(d: Dictionary, dist: float, speed: float) -> void:
	for k: String in ["wheel_f", "wheel_r"]:
		var w := d[k] as MeshInstance3D
		if w != null:
			w.rotation.x = -fposmod(dist / float(d.r), TAU)
			w.set_instance_shader_parameter("spin", speed / float(d.r))


## Lenker, Gabel und Vorderrad drehen, Hände und Oberkörper folgen
static func steer(d: Dictionary, angle: float) -> void:
	angle = clampf(angle, -0.44, 0.44)
	(d.fork as Node3D).basis = (d.fork0 as Basis) * Basis(Vector3.UP, angle)
	if d.rider != null:
		(d.rider as BikeRider).steer = angle


## Bewegung wählen. Beim Treten folgt die Kurbel dem Tempo über die Übersetzung.
static func ride(d: Dictionary, what: String, speed := 0.0) -> void:
	var ap := d.anim as AnimationPlayer
	if ap == null:
		return
	if ap.current_animation != what:
		ap.play(what, BLEND)
	ap.speed_scale = speed / float(d.dev) if what == RIDE else 1.0


static func set_lights(d: Dictionary, on: float) -> void:
	for mi: MeshInstance3D in d.lights:
		mi.set_instance_shader_parameter("lights_on", on)
