class_name DamageDebris
extends RefCounted
## Abgefallene Bauteile: Physikkörper mit begrenzter Zahl und Lebensdauer. Sie liegen auf einer eigenen Ebene, der
## Verkehr fährt darüber hinweg, ohne hängen zu bleiben. Verschwinden dürfen sie nur, wenn sie niemand sieht oder die
## Zahl überschritten ist, dann das älteste zuerst.

const LAYER := 32
const MAX := 36
const LIFE := 90.0

static var list: Array = []            # [RigidBody3D, Ablaufzeit in ms, Nummer des CarDamage, von dem das Teil stammt]


static func clear() -> void:
	for e in list:
		if is_instance_valid(e[0]):
			(e[0] as Node).queue_free()
	list.clear()


## Alle Teile eines Wagens einsammeln. Nach der Reparatur sitzt der Stoßfänger wieder am Auto, der alte darf nicht daneben liegen bleiben
static func clear_of(from: int) -> void:
	for i in range(list.size() - 1, -1, -1):
		if int(list[i][2]) == from:
			if is_instance_valid(list[i][0]):
				(list[i][0] as Node).queue_free()
			list.remove_at(i)


## Abgerissenes Rad: Kopie des Radknotens in einem liegenden Zylinder, rollt frei aus
static func add_wheel(parent: Node, node: Node3D, vel: Vector3, spin: Vector3, from := 0) -> RigidBody3D:
	var b := RigidBody3D.new()
	b.name = "Rad"
	b.collision_layer = LAYER
	b.collision_mask = 1
	b.mass = 19.0
	b.linear_damp = 0.08
	b.angular_damp = 0.25
	b.continuous_cd = true
	var pm := PhysicsMaterial.new()
	pm.friction = 0.9
	pm.bounce = 0.35
	b.physics_material_override = pm
	var cs := CollisionShape3D.new()
	var cy := CylinderShape3D.new()
	cy.radius = 0.335
	cy.height = 0.215
	cs.shape = cy
	cs.rotation = Vector3(0, 0, PI * 0.5)
	b.add_child(cs)
	var copy := node.duplicate(0) as Node3D
	copy.visible = true
	# Am Wagen hängen die Räder am Fernmodell. Das lose Rad hat keins mehr, der Verweis ginge hier ins Leere
	for g: Node3D in [copy] + copy.find_children("*", "Node3D", true, false):
		g.visibility_parent = NodePath()
		if g is GeometryInstance3D:
			(g as GeometryInstance3D).visibility_range_begin = 0.0
			(g as GeometryInstance3D).visibility_range_end = 120.0
	b.add_child(copy)
	parent.add_child(b)
	b.global_transform = Transform3D(node.global_transform.basis.orthonormalized(), node.global_position)
	copy.transform = Transform3D.IDENTITY
	b.linear_velocity = vel
	b.angular_velocity = spin
	list.append([b, Time.get_ticks_msec() + int(LIFE * 1000.0), from])
	_trim()
	return b


## pts: äußerste Punkte des verformten Teils in Wagenkoordinaten (tools/damage/part_points.py). Ohne sie bleibt es beim Quader
static func add(parent: Node, mesh: Mesh, mat_of: Callable, xf: Transform3D, box: AABB, mass: float, vel: Vector3, spin: Vector3, pts := PackedVector3Array(), from := 0) -> RigidBody3D:
	var b := RigidBody3D.new()
	b.name = "Truemmerteil"
	b.collision_layer = LAYER
	b.collision_mask = 1
	b.mass = mass
	b.linear_damp = 0.05
	b.angular_damp = 0.6
	b.continuous_cd = true
	var pm := PhysicsMaterial.new()
	pm.friction = 0.65
	pm.bounce = 0.18
	b.physics_material_override = pm
	b.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	b.center_of_mass = Vector3.ZERO
	# Ursprung des Körpers in die Teilmitte legen, das Netz bleibt in Wagenkoordinaten
	var c := box.get_center()
	var cs := CollisionShape3D.new()
	if pts.size() >= 4 and box.size[box.size.min_axis_index()] > 0.02:
		# Ein Stoßfänger ist gebogen und nach dem Aufprall schmaler als vorher. Im Quader lag er sichtbar über der Straße
		var hull := ConvexPolygonShape3D.new()
		var local := PackedVector3Array()
		for p in pts:
			local.append(p - c)
		hull.points = local
		hull.margin = 0.005
		cs.shape = hull
	else:
		var bs := BoxShape3D.new()
		bs.size = (box.size * 0.86).max(Vector3(0.04, 0.04, 0.04))
		cs.shape = bs
	b.add_child(cs)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	for i in mesh.get_surface_count():
		mi.set_surface_override_material(i, mat_of.call(mesh.surface_get_material(i)))
	mi.position = -c
	mi.custom_aabb = mesh.get_aabb().grow(0.6)
	mi.visibility_range_end = 120.0
	if box.size[box.size.max_axis_index()] < 0.45:      # Spiegel, Leuchte, Kennzeichen: Der Schatten ist kaum größer als das Teil
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	b.add_child(mi)
	parent.add_child(b)
	b.global_transform = xf * Transform3D(Basis(), c)
	b.linear_velocity = vel
	b.angular_velocity = spin
	list.append([b, Time.get_ticks_msec() + int(LIFE * 1000.0), from])
	_trim()
	return b


static func _trim() -> void:
	var now := Time.get_ticks_msec()
	for i in range(list.size() - 1, -1, -1):
		if not is_instance_valid(list[i][0]):
			list.remove_at(i)
		elif now > int(list[i][1]):
			(list[i][0] as Node).queue_free()
			list.remove_at(i)
	while list.size() > int(MAX * DamageFx.share()):
		(list.pop_front()[0] as Node).queue_free()
