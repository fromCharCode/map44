class_name DamageFx
extends Node3D
## Effekte aller beschädigten Wagen an einer Stelle: Funken, Splitter, liegenbleibende Krümel, Flüssigkeit auf der Straße,
## dazu Dampf, Rauch und Feuer je Wagen. Entsteht beim ersten Treffer unter dem Elternknoten des Wagens; Krümel und Pfützen
## sind Ringe fester Größe, die ältesten werden überschrieben.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const N_CRUMB := 2400
const N_FLUID := 700
const GLOW := Color(1.0, 0.68, 0.36)   # Lichtfarbe des Feuers. Godot rechnet sie linear um: Mit 0,52 und 0,18 blieb am Boden nur Dunkelrot übrig
const QUALM := Vector2(1.9, 2.7)       # kleinster und größter Maßstab eines Qualmballens im Vollbrand
const SHINE := 0.05                     # s zwischen zwei Lagen des Feuerscheins
const FLAME_LIFE := 2.0                # s, so lange steht eine Flamme an ihrem Spalt

static var _one: DamageFx
static var _noise: Texture2D
static var _flames: Texture2D
static var _lead: Node3D               # der Brand, der mit vollem Aufwand gezeichnet wird: der nächste zur Kamera
static var _lead_d := INF

var _spark: Array[GPUParticles3D] = []
var _si := 0
var _chip: Array[GPUParticles3D] = []
var _ci := 0
var _dust: Array[GPUParticles3D] = []
var _di := 0
var _crumb: MultiMesh
var _crumb_i := 0
var _fluid: MultiMesh
var _fluid_i := 0
var _wait: Array = []                  # Krümel, die noch fliegen: [Zeit, Transform, Farbe]
var _rng := RandomNumberGenerator.new()


static func of(n: Node) -> DamageFx:
	if _one == null or not is_instance_valid(_one) or not _one.is_inside_tree():
		_one = DamageFx.new()
		_one.name = "SchadenEffekte"
		n.get_tree().current_scene.add_child(_one) if n.get_tree().current_scene != null else n.get_tree().root.add_child(_one)
	return _one


## Anteil der Trümmer und Krümel je Grafikstufe
static func share() -> float:
	return clampf(0.35 + 0.22 * GameSettings.quality, 0.35, 1.0)


## Alle statischen Zwischenspeicher des Schadensmodells leeren (Programmende, siehe main.gd)
static func release() -> void:
	_one = null
	_noise = null
	_flames = null
	_lead = null
	DamageLook.clear_cache()
	DamageDebris.list.clear()
	DamageMask.release()
	DamageField.release()
	DamageSound.clear()


static func noise() -> Texture2D:
	if _noise == null:
		var fn := FastNoiseLite.new()
		fn.frequency = 0.018
		fn.fractal_octaves = 4
		var im := fn.get_seamless_image(256, 256)
		im.generate_mipmaps()
		_noise = ImageTexture.create_from_image(im)
	return _noise


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	for i in 5:
		_spark.append(_make_spark())
	for i in 4:
		_chip.append(_make_chip())
	var cm := BoxMesh.new()
	cm.size = Vector3(1, 0.7, 1)
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	m.roughness = 0.12
	m.metallic_specular = 0.7
	cm.material = m
	_crumb = _ring(cm, N_CRUMB, 60.0)
	var pm := PlaneMesh.new()
	pm.size = Vector2(1, 1)
	var fm := ShaderMaterial.new()
	fm.shader = load("res://shaders/damage_fluid.gdshader")
	fm.set_shader_parameter("noise_tex", noise())
	fm.render_priority = 2
	pm.material = fm
	_fluid = _ring(pm, N_FLUID, 160.0)


## Alle Effekte einmal unsichtbar klein zünden, damit ihre Shader schon übersetzt sind
func warm() -> void:
	DamageSound.warm(self)
	var at := Vector3(0, -60, 0)
	for p in [_spark[0], _chip[0]]:
		(p as GPUParticles3D).global_position = at
		(p as GPUParticles3D).restart()
	var tmp := Node3D.new()
	add_child(tmp)
	tmp.position = at
	set_smoke(make_smoke(tmp, Vector3.ZERO), Color(1, 1, 1, 0.1), 0.1)
	set_fire(make_fire(tmp, Vector3.ZERO), 0.1, 0.0)
	dust(at, Vector3.ZERO, 0.1)
	get_tree().create_timer(1.0).timeout.connect(tmp.queue_free)


func _ring(mesh: Mesh, n: int, far: float) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = n                       # Puffer beginnt mit Nullen, also unsichtbar
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.custom_aabb = AABB(Vector3(-30000, -600, -30000), Vector3(60000, 2000, 60000))
	add_child(mi)
	return mm


func _particles(n: int, life: float, pm: ParticleProcessMaterial, mesh: Mesh) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = n
	p.lifetime = life
	p.local_coords = false
	p.emitting = false
	p.process_material = pm
	p.draw_pass_1 = mesh
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3(-14, -4, -14), Vector3(28, 14, 28))
	add_child(p)
	return p


func _make_spark() -> GPUParticles3D:
	var pm := ParticleProcessMaterial.new()
	pm.spread = 38.0
	pm.gravity = Vector3(0, -9.8, 0)
	pm.damping_min = 0.2
	pm.damping_max = 1.4
	pm.scale_min = 0.5
	pm.scale_max = 1.2
	pm.lifetime_randomness = 0.6
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = 0.10
	var q := QuadMesh.new()
	q.size = Vector2(0.012, 0.22)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/damage_spark.gdshader")
	q.material = m
	var p := _particles(70, 0.75, pm, q)
	p.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	p.one_shot = true
	p.explosiveness = 0.92
	return p


func _make_chip() -> GPUParticles3D:
	var pm := ParticleProcessMaterial.new()
	pm.spread = 55.0
	pm.gravity = Vector3(0, -9.8, 0)
	pm.scale_min = 0.4
	pm.scale_max = 1.6
	pm.angle_min = -180.0
	pm.angle_max = 180.0
	pm.particle_flag_rotate_y = true
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(0.35, 0.2, 0.35)
	var b := PrismMesh.new()
	b.size = Vector3(0.030, 0.020, 0.010)
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 0.4
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	b.material = m
	var p := _particles(90, 0.85, pm, b)
	p.one_shot = true
	p.explosiveness = 0.97
	return p


## Funkenregen: Ort, Richtung und Stärke 0..1
func sparks(at: Vector3, dir: Vector3, power: float, carry := Vector3.ZERO) -> void:
	var p := _spark[_si % _spark.size()]
	_si += 1
	var pm := p.process_material as ParticleProcessMaterial
	var v := dir.normalized() * (2.0 + 6.0 * power) + Vector3.UP * 1.2 + carry * 0.55
	pm.direction = v.normalized()
	pm.initial_velocity_min = v.length() * 0.35
	pm.initial_velocity_max = v.length() * 1.25
	p.amount_ratio = clampf(0.15 + 0.85 * power, 0.1, 1.0)
	p.global_position = at
	p.restart()


## Splitter von Kunststoff und Lack im Flug, ein Teil bleibt auf der Straße liegen
func chips(at: Vector3, carry: Vector3, col: Color, power: float) -> void:
	var p := _chip[_ci % _chip.size()]
	_ci += 1
	var pm := p.process_material as ParticleProcessMaterial
	var v := carry * 0.5 + Vector3.UP * (1.2 + 2.0 * power)
	pm.direction = v.normalized()
	pm.initial_velocity_min = v.length() * 0.4
	pm.initial_velocity_max = v.length() * 1.3
	pm.color = col
	p.amount_ratio = clampf(power, 0.1, 1.0)
	p.global_position = at
	p.restart()
	litter(at, carry * 0.35, col, int(10 + 34 * power), 0.8, 0.006, 0.030)


## Staubwolke beim Aufprall auf Putz, Stein oder Beton: steht kurz und zieht flach ab
func dust(at: Vector3, carry: Vector3, power: float) -> void:
	if _dust.is_empty():
		for i in 3:
			_dust.append(_make_dust())
	var p := _dust[_di % _dust.size()]
	_di += 1
	(p.process_material as ParticleProcessMaterial).direction = (carry * 0.2 + Vector3.UP * 0.8).normalized()
	p.amount_ratio = clampf(0.25 + 0.75 * power, 0.2, 1.0)
	p.global_position = at
	p.restart()


func _make_dust() -> GPUParticles3D:
	var p := make_smoke(self, Vector3.ZERO)
	var pm := p.process_material as ParticleProcessMaterial
	pm.spread = 80.0
	pm.initial_velocity_min = 0.4
	pm.initial_velocity_max = 2.4
	pm.damping_min = 1.6
	pm.damping_max = 3.0
	pm.gravity = Vector3(0.10, -0.05, 0.04)
	pm.scale_min = 0.6
	pm.scale_max = 1.3
	pm.emission_box_extents = Vector3(0.5, 0.3, 0.5)
	pm.color = Color(0.46, 0.42, 0.37, 0.26)
	p.amount = 22
	p.lifetime = 1.9
	p.one_shot = true
	p.explosiveness = 0.94
	return p


## Glaskrümel einer zerfallenen Scheibe
func glass(at: Vector3, carry: Vector3, area: float, tint := Color(0.66, 0.74, 0.72)) -> void:
	litter(at, carry * 0.45, tint, clampi(int(420.0 * area), 24, 260), 0.75, 0.005, 0.011)


## Krümel fallen im Bogen und bleiben liegen; bis dahin sind sie unterwegs und noch nicht zu sehen
func litter(at: Vector3, carry: Vector3, col: Color, n: int, spread: float, s0: float, s1: float) -> void:
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 0.3, at + Vector3.DOWN * 4.0, 1)
	var hit := space.intersect_ray(q)
	var y: float = hit["position"].y if not hit.is_empty() else at.y - 0.8
	var fall := sqrt(maxf(at.y - y, 0.1) * 2.0 / 9.81)
	for i in maxi(int(n * share()), 6):
		var t := fall * _rng.randf_range(0.8, 1.7)
		var r := spread * sqrt(_rng.randf()) * (0.4 + 0.6 * _rng.randf())
		var a := _rng.randf() * TAU
		var p := Vector3(at.x + cos(a) * r, y + 0.004, at.z + sin(a) * r) + Vector3(carry.x, 0, carry.z) * t
		var s := _rng.randf_range(s0, s1)
		var b := Basis(Vector3.UP, _rng.randf() * TAU) * Basis(Vector3.RIGHT, _rng.randf_range(-0.4, 0.4))
		_wait.append([t, Transform3D(b.scaled(Vector3(s, s, s * _rng.randf_range(0.6, 1.5))), p), col.lightened(_rng.randf_range(0.0, 0.25))])


func _process(delta: float) -> void:
	var i := _wait.size() - 1
	while i >= 0:
		_wait[i][0] = float(_wait[i][0]) - delta
		if float(_wait[i][0]) <= 0.0:
			_crumb.set_instance_transform(_crumb_i, _wait[i][1])
			_crumb.set_instance_color(_crumb_i, _wait[i][2])
			_crumb_i = (_crumb_i + 1) % N_CRUMB
			_wait[i] = _wait[-1]
			_wait.pop_back()
		i -= 1


## Verpuffung: kurzer Feuerball, der in schwarzen Qualm übergeht, Lichtblitz, Funken und ein verrußter Fleck am Boden
func blast(at: Vector3) -> void:
	var root := Node3D.new()
	add_child(root)
	root.global_position = at
	var l := OmniLight3D.new()
	l.light_color = GLOW
	l.omni_attenuation = 1.4
	l.omni_range = 26.0
	l.light_energy = 26.0
	l.position = Vector3(0, 0.9, 0)
	root.add_child(l)
	var tw := create_tween()
	tw.tween_property(l, "light_energy", 0.0, 0.9).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	var sm := make_smoke(root, Vector3.ZERO)
	var pm := sm.process_material as ParticleProcessMaterial
	pm.spread = 75.0
	pm.initial_velocity_min = 1.5
	pm.initial_velocity_max = 6.0
	pm.damping_min = 2.2
	pm.damping_max = 4.2
	pm.gravity = Vector3(0.15, 2.0, 0.05)
	pm.scale_min = 1.4
	pm.scale_max = 2.6
	sm.amount = 44
	sm.lifetime = 4.2
	sm.one_shot = true
	sm.explosiveness = 0.92
	sm.visibility_aabb = AABB(Vector3(-9, -3, -9), Vector3(18, 18, 18))
	_smoke_mat(sm, 1.0, 0.20, 1.0)
	set_smoke(sm, Color(0.030, 0.029, 0.028, 0.95), 1.0)
	get_tree().create_timer(6.0).timeout.connect(root.queue_free)
	sparks(at, Vector3.UP, 1.0)
	sparks(at + Vector3(0.4, 0, 0.3), Vector3(0.6, 1, 0.2), 1.0)
	for i in 5:
		drip(at + Vector3(_rng.randf_range(-0.9, 0.9), 0, _rng.randf_range(-0.9, 0.9)), _rng.randf_range(0.9, 1.9), 1.0)


## Tropfen auf die Straße; oil 0 Kühlwasser, 1 Öl
func drip(at: Vector3, size: float, oil: float) -> void:
	var q := PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 3.0, 1)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return
	var n: Vector3 = hit["normal"]
	var t := n.cross(Vector3.RIGHT if absf(n.x) < 0.8 else Vector3.BACK).normalized()
	var b := Basis(t * size, n, n.cross(t) * -size * _rng.randf_range(0.7, 1.3))
	_fluid.set_instance_transform(_fluid_i, Transform3D(b, (hit["position"] as Vector3) + n * (0.012 + 0.00002 * _fluid_i)))
	_fluid.set_instance_color(_fluid_i, Color(oil, _rng.randf(), 0.0, _rng.randf_range(0.6, 1.0)))
	_fluid_i = (_fluid_i + 1) % N_FLUID


## Dauerrauch am Motorraum eines Wagens. Farbe und Menge stellt set_smoke()
static func make_smoke(parent: Node3D, at: Vector3) -> GPUParticles3D:
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0, 1, 0)
	pm.spread = 16.0
	pm.initial_velocity_min = 0.7
	pm.initial_velocity_max = 1.7
	pm.gravity = Vector3(0.12, 0.55, 0.05)
	pm.damping_min = 0.25
	pm.damping_max = 0.6
	pm.angle_min = -180.0
	pm.angle_max = 180.0
	pm.angular_velocity_min = -22.0
	pm.angular_velocity_max = 22.0
	pm.scale_min = 1.0
	pm.scale_max = 1.8
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(0.58, 0.05, 0.20)
	var sc := Curve.new()
	sc.add_point(Vector2(0.0, 0.32))
	sc.add_point(Vector2(0.35, 0.85))
	sc.add_point(Vector2(1.0, 2.2))
	sc.max_value = 3.0
	var sct := CurveTexture.new()
	sct.curve = sc
	pm.scale_curve = sct
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 0.0))
	g.add_point(0.015, Color(1, 1, 1, 0.9))          # sofort dicht: Bei 0,10 begann der Dampf erst einen halben Meter über dem Motorraum
	g.add_point(0.55, Color(1, 1, 1, 0.55))
	g.set_color(g.get_point_count() - 1, Color(1, 1, 1, 0.0))        # der letzte Punkt, nicht Nummer 1: add_point schiebt ihn nach hinten
	var gt := GradientTexture1D.new()
	gt.gradient = g
	pm.color_ramp = gt
	var p := GPUParticles3D.new()
	p.amount = 56
	p.lifetime = 3.2
	p.local_coords = false
	p.emitting = false
	p.randomness = 0.15                       # gleichmäßig nachliefern: Bei 0.5 kamen Teilchen stoßweise, die Fahne zerfiel in Bälle
	p.process_material = WERKSTOFF_VORRAT.teilchen("Qualm", pm)
	var q := QuadMesh.new()
	q.size = Vector2(0.75, 0.75)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/damage_smoke.gdshader")
	m.set_shader_parameter("noise_tex", noise())
	m.set_shader_parameter("rise", 1.2)
	q.material = m
	p.draw_pass_1 = q
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3(-9, -2, -9), Vector3(18, 14, 18))
	p.position = at
	parent.add_child(p)
	return p


## trail: Dampffahne am fahrenden Wagen (make_smoke unverändert). Brand und Explosion stellen Menge und Größe selbst ein
static func set_smoke(p: GPUParticles3D, col: Color, amount: float, trail := false) -> void:
	var pm := p.process_material as ParticleProcessMaterial
	pm.color = col
	p.amount_ratio = clampf(amount, 0.03, 1.0)
	if trail:
		# In Fahrt zieht der Fahrtwind die Fahne in die Länge: Bei 40 km/h lagen die Ballen fast einen Meter auseinander und der
		# Dampf war aus der Verfolgeransicht nicht mehr zu sehen. Also mehr und größere
		var fast := smoothstep(1.5, 9.0, float(p.get_meta("speed", 0.0)))
		p.amount_ratio *= lerpf(0.58, 0.8, fast)
		pm.scale_min = lerpf(1.0, 1.4, fast)
		pm.scale_max = lerpf(1.8, 2.2, fast)
		# Über der Haube schleppt der Wagen die Luft mit, die Fahne streicht vor der Scheibe hoch und übers Dach. Mit 0,45 blieb sie so
		# schnell zurück, dass sie nach einer Viertelsekunde am Fahrer vorbei war, bevor er sie überhaupt sah
		pm.inherit_velocity_ratio = 0.80 * fast
		pm.initial_velocity_min = lerpf(0.7, 1.2, fast)
		pm.initial_velocity_max = lerpf(1.7, 2.4, fast)
		pm.damping_min = lerpf(0.25, 2.5, fast)
		pm.damping_max = lerpf(0.6, 4.0, fast)
		pm.color.a = minf(col.a * lerpf(1.0, 1.25, fast), 0.8)
		_stream(p, col, amount, fast)
	p.emitting = amount > 0.02
	if not p.is_inside_tree():
		return
	# Steht der Wagen, bekommt die ganze Fahne eine gemeinsame Zeichnung. In Fahrt reißt sie ohnehin auseinander
	var at := p.global_position
	var now := Time.get_ticks_usec()
	var dt := (now - int(p.get_meta("now", now))) * 1e-6
	var sp := 0.0
	if dt > 0.0:
		sp = lerpf(p.get_meta("speed", 0.0), at.distance_to(p.get_meta("at", at)) / dt, clampf(dt * 6.0, 0.0, 1.0))
	p.set_meta("now", now)
	p.set_meta("at", at)
	p.set_meta("speed", sp)
	var m := (p.draw_pass_1 as QuadMesh).material as ShaderMaterial
	m.set_shader_parameter("fire", Vector4(at.x, at.y, at.z, 1.0))
	m.set_shader_parameter("still", 1.0 - smoothstep(0.6, 3.0, sp))
	if trail:
		m.set_shader_parameter("thick", 0.35 * smoothstep(0.35, 0.8, amount))       # kräftiger Dampf reißt später auf


## Dampf, der in Fahrt über die Haube und vor der Scheibe hoch übers Dach streicht. Er rechnet im Wagen statt in der Welt: Die Teilchen
## der Fahne bleiben bei 40 km/h nach einer Drittelsekunde hinter der Scheibe zurück, vom Fahrersitz war davon kaum etwas zu sehen
static func _stream(p: GPUParticles3D, col: Color, amount: float, fast: float) -> void:
	var s := p.get_node_or_null("Strom") as GPUParticles3D
	var on := fast > 0.08 and amount > 0.05
	if s == null:
		if not on:
			return
		var pm := ParticleProcessMaterial.new()
		pm.direction = Vector3(0, 1, 0.15)
		pm.spread = 12.0
		pm.initial_velocity_min = 0.7
		pm.initial_velocity_max = 1.25
		pm.angle_min = -180.0
		pm.angle_max = 180.0
		pm.angular_velocity_min = -60.0
		pm.angular_velocity_max = 60.0
		pm.scale_min = 0.8
		pm.scale_max = 1.35
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		pm.emission_box_extents = Vector3(0.60, 0.03, 0.28)
		var sc := Curve.new()
		sc.add_point(Vector2(0.0, 0.45))
		sc.add_point(Vector2(1.0, 1.7))
		sc.max_value = 2.0
		var sct := CurveTexture.new()
		sct.curve = sc
		pm.scale_curve = sct
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 0.0))
		g.add_point(0.06, Color(1, 1, 1, 1.0))
		g.add_point(0.60, Color(1, 1, 1, 0.75))
		g.set_color(g.get_point_count() - 1, Color(1, 1, 1, 0.0))
		var gt := GradientTexture1D.new()
		gt.gradient = g
		pm.color_ramp = gt
		s = GPUParticles3D.new()
		s.name = "Strom"
		s.amount = 44
		s.lifetime = 0.8
		s.local_coords = true
		s.randomness = 0.2
		s.process_material = WERKSTOFF_VORRAT.teilchen("Strom", pm)
		var q := QuadMesh.new()
		q.size = Vector2(0.75, 0.75)
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/damage_smoke.gdshader")
		m.set_shader_parameter("noise_tex", noise())
		q.material = m
		s.draw_pass_1 = q
		s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		s.visibility_aabb = AABB(Vector3(-2, -1, -1.5), Vector3(4, 4, 6))
		p.add_child(s)
	s.emitting = on
	s.amount_ratio = clampf(0.25 + amount, 0.05, 1.0)
	var mat := s.process_material as ParticleProcessMaterial
	mat.color = Color(col.r, col.g, col.b, minf(col.a * 1.35, 0.7) * fast)
	mat.gravity = Vector3(0, 0.7, lerpf(1.5, 8.5, fast))              # Fahrtwind, +z ist hinten


static func _smoke_mat(p: GPUParticles3D, glow: float, cool: float, thick: float) -> void:
	var m := (p.draw_pass_1 as QuadMesh).material as ShaderMaterial
	m.set_shader_parameter("glow", glow)
	m.set_shader_parameter("cool", cool)
	m.set_shader_parameter("thick", thick)


static func flames() -> Texture2D:
	if _flames == null:
		_flames = load("res://assets/textures/damage/damage_fire.png")
	return _flames


static func _curve(pts: Array, top: float) -> CurveTexture:
	var c := Curve.new()
	c.max_value = top
	for p in pts:
		c.add_point(p)
	var t := CurveTexture.new()
	t.curve = c
	return t


## Brand am Motorraum: Flammen aus den Spalten (place_fire), schwarzer Qualm darüber, Glut und unruhiger Lichtschein
static func make_fire(parent: Node3D, at: Vector3) -> Node3D:
	var root := Node3D.new()
	root.position = at
	parent.add_child(root)
	# Flammen stehen am Wagen und wandern mit; den Fahrtwind biegt der Shader hinein
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0, 1, 0)
	pm.spread = 0.0
	pm.initial_velocity_min = 0.0
	pm.initial_velocity_max = 0.0
	pm.gravity = Vector3.ZERO
	pm.angle_min = -180.0                    # dreht nichts, liefert dem Shader nur einen Zufallswert je Teilchen
	pm.angle_max = 180.0
	pm.scale_min = 0.62
	pm.scale_max = 1.12
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_POINTS
	var p := GPUParticles3D.new()
	p.name = "Flammen"
	p.amount = [8, 12, 16, 18][clampi(GameSettings.quality, 0, 3)]
	p.lifetime = FLAME_LIFE
	p.randomness = 0.35
	p.local_coords = true
	p.draw_order = GPUParticles3D.DRAW_ORDER_VIEW_DEPTH
	p.process_material = WERKSTOFF_VORRAT.teilchen("Flammen", pm)
	var q := QuadMesh.new()
	q.size = Vector2(1.0, 1.5)               # Seitenverhältnis der gerechneten Bilder
	q.center_offset = Vector3(0, 0.72, 0)
	q.subdivide_depth = 6                    # damit sich die Flamme im Wind biegt
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/damage_fire.gdshader")
	m.set_shader_parameter("noise_tex", noise())
	m.set_shader_parameter("flip_tex", flames())
	m.set_shader_parameter("play", FLAME_LIFE)
	m.render_priority = 1                    # vor dem Qualm, sonst verdeckt der eigene Rauch die Flammen
	q.material = m
	p.draw_pass_1 = q
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3(-4, -1, -4), Vector3(8, 5, 8))
	root.add_child(p)
	place_fire(root, at, PackedVector3Array([at]))
	# Qualm: reißt oben aus den Flammen ab, unten noch glühend und vom Feuer beleuchtet
	var sm := make_smoke(root, Vector3(0, 0.55, 0))
	sm.name = "Qualm"
	# wenige große Ballen decken so gut wie viele kleine und kosten weniger
	sm.amount = [20, 30, 42, 52][clampi(GameSettings.quality, 0, 3)]
	sm.lifetime = 5.5
	sm.visibility_aabb = AABB(Vector3(-14, -3, -14), Vector3(28, 24, 28))
	var sp := sm.process_material as ParticleProcessMaterial
	sp.spread = 9.0
	sp.initial_velocity_min = 1.8
	sp.initial_velocity_max = 2.4
	sp.gravity = Vector3(0.40, 0.45, 0.15)
	sp.damping_min = 0.15
	sp.damping_max = 0.35
	# schon über den Flammen so groß, dass sich drei bis vier Ballen überdecken: Darunter blieben Löcher, durch die der Himmel schien
	sp.scale_min = QUALM.x
	sp.scale_max = QUALM.y
	sp.emission_box_extents = Vector3(0.45, 0.18, 0.25)
	sp.scale_curve = _curve([Vector2(0.0, 0.42), Vector2(0.22, 1.0), Vector2(1.0, 2.3)], 2.5)
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 0.0))
	g.add_point(0.07, Color(1, 1, 1, 0.85))
	g.add_point(0.45, Color(1, 1, 1, 0.75))
	g.set_color(g.get_point_count() - 1, Color(1, 1, 1, 0.0))        # der letzte Punkt, nicht Nummer 1: add_point schiebt ihn nach hinten
	var gt := GradientTexture1D.new()
	gt.gradient = g
	sp.color_ramp = gt
	_smoke_mat(sm, 0.0, 0.13, 1.0)
	((sm.draw_pass_1 as QuadMesh).material as ShaderMaterial).set_shader_parameter("rise", 2.1)
	# Glut: Rußflocken und Funken, die im Aufwind taumeln
	var ep := ParticleProcessMaterial.new()
	ep.direction = Vector3(0, 1, 0)
	ep.spread = 24.0
	ep.initial_velocity_min = 0.9
	ep.initial_velocity_max = 2.8
	ep.gravity = Vector3(0.35, 0.9, 0.12)
	ep.scale_min = 0.5
	ep.scale_max = 1.3
	ep.lifetime_randomness = 0.5
	ep.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	ep.emission_box_extents = Vector3(0.55, 0.10, 0.35)
	ep.turbulence_enabled = true
	ep.turbulence_noise_strength = 1.6
	ep.turbulence_noise_scale = 2.2
	ep.turbulence_influence_min = 0.06
	ep.turbulence_influence_max = 0.20
	var e := GPUParticles3D.new()
	e.name = "Glut"
	e.amount = [10, 18, 30, 40][clampi(GameSettings.quality, 0, 3)]
	e.lifetime = 1.7
	e.randomness = 0.8
	e.process_material = WERKSTOFF_VORRAT.teilchen("Glut", ep)
	e.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	var eq := QuadMesh.new()
	eq.size = Vector2(0.009, 0.034)
	var em := ShaderMaterial.new()
	em.shader = load("res://shaders/damage_spark.gdshader")
	em.set_shader_parameter("bright", 2.6)
	em.set_shader_parameter("warm", 0.55)
	em.render_priority = 2
	eq.material = em
	e.draw_pass_1 = eq
	e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	e.visibility_aabb = AABB(Vector3(-5, -2, -5), Vector3(10, 10, 10))
	root.add_child(e)
	var l := OmniLight3D.new()
	l.name = "Schein"
	l.light_color = GLOW
	l.omni_range = 8.0
	l.omni_attenuation = 1.2
	l.distance_fade_enabled = true
	l.distance_fade_begin = 90.0
	l.distance_fade_length = 30.0
	l.distance_fade_shadow = 45.0
	l.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
	l.shadow_blur = 2.0
	l.light_size = 0.0
	root.add_child(l)
	var h := MeshInstance3D.new()
	h.name = "Flimmern"
	var hq := QuadMesh.new()
	hq.size = Vector2(1.9, 2.6)
	hq.center_offset = Vector3(0, 1.5, 0)
	var hm := ShaderMaterial.new()
	hm.shader = load("res://shaders/damage_haze.gdshader")
	hm.set_shader_parameter("noise_tex", noise())
	hm.render_priority = -1                 # vor Rauch und Flammen, sonst verdeckte das verschobene Bild sie
	hq.material = hm
	h.mesh = hq
	h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	h.visibility_range_end = 45.0
	h.visible = GameSettings.quality > 0
	root.add_child(h)
	return root


## Flammen auf die Spalte des (verformten) Wagens setzen. at = Mitte, gaps = Lage im Wagen, die ersten brennen zuerst
static func place_fire(root: Node3D, at: Vector3, gaps: PackedVector3Array) -> void:
	root.position = at
	var data := PackedFloat32Array()
	for g in gaps:
		data.append_array([g.x - at.x, g.y - at.y, g.z - at.z])
	var pm := (root.get_node("Flammen") as GPUParticles3D).process_material as ParticleProcessMaterial
	pm.emission_point_texture = ImageTexture.create_from_image(Image.create_from_data(gaps.size(), 1, false, Image.FORMAT_RGBF, data.to_byte_array()))
	pm.emission_point_count = gaps.size()
	root.set_meta("gaps", gaps.size())


## Zeichnet dieser Brand mit vollem Aufwand? Nur einer zugleich: der nächste zur Kamera, mit Vorsprung für den bisherigen,
## damit die Rolle nicht hin und her springt
static func _is_lead(root: Node3D, on: bool) -> bool:
	if _lead != null and not is_instance_valid(_lead):
		_lead = null
	if not on or not root.is_inside_tree():
		if _lead == root:
			_lead = null
		return false
	var cam := root.get_viewport().get_camera_3d()
	var d := root.global_position.distance_to(cam.global_position) if cam != null else 0.0
	if _lead == null or _lead == root or d < _lead_d * 0.7:
		_lead = root
		_lead_d = d
	return _lead == root


## power 0..1, t = laufende Zeit des Wagens (s)
static func set_fire(root: Node3D, power: float, t: float) -> void:
	var on := power > 0.02
	var lead := _is_lead(root, on)
	var p := root.get_node("Flammen") as GPUParticles3D
	var pm := p.process_material as ParticleProcessMaterial
	var n := int(root.get_meta("gaps", 1))
	pm.emission_point_count = clampi(ceili(n * (0.15 + 0.95 * power)), 1, n)
	var big := 0.42 + 0.68 * power
	pm.scale_min = big * 0.70
	pm.scale_max = big * 1.25
	p.amount_ratio = clampf(0.25 + 0.75 * power, 0.0, 1.0) * (1.0 if lead else 0.6)
	p.emitting = on
	# Wind am Wagen aus der Bewegung des Feuers selbst, damit Flammen und Schein auch an Verkehrsautos stimmen
	var v := Vector3.ZERO
	if root.is_inside_tree():
		var at := root.global_position
		var dt := t - float(root.get_meta("t", t))
		if dt > 0.004:
			v = (at - (root.get_meta("at", at) as Vector3)) / dt
			v = (root.get_meta("v", Vector3.ZERO) as Vector3).lerp(v.limit_length(40.0), clampf(dt * 8.0, 0.0, 1.0))
			root.set_meta("v", v)
			root.set_meta("at", at)
			root.set_meta("t", t)
		else:
			v = root.get_meta("v", Vector3.ZERO)
		if not root.has_meta("t"):
			root.set_meta("t", t)
			root.set_meta("at", at)
	var fm := (p.draw_pass_1 as QuadMesh).material as ShaderMaterial
	fm.set_shader_parameter("wind", Vector3(0.45 + 0.25 * sin(t * 0.9), 0.0, 0.18 + 0.2 * sin(t * 0.6 + 1.0)) - v)
	fm.set_shader_parameter("power", power)
	var sm := root.get_node("Qualm") as GPUParticles3D
	sm.position.y = 0.30 + 0.75 * big
	# beginnender Brand qualmt grau, der Vollbrand fast schwarz und breit
	var col := Color(0.120, 0.115, 0.110).lerp(Color(0.036, 0.034, 0.032), smoothstep(0.25, 0.80, power))
	col.a = lerpf(0.55, 0.94, smoothstep(0.05, 0.5, power))
	set_smoke(sm, col, (0.5 + 0.5 * power) * (1.0 if lead else 0.5) if on else 0.0)
	var sp := sm.process_material as ParticleProcessMaterial
	sp.scale_min = QUALM.x * lerpf(0.55, 1.0, power)
	sp.scale_max = QUALM.y * lerpf(0.55, 1.0, power)
	var qm := (sm.draw_pass_1 as QuadMesh).material as ShaderMaterial
	var mid := root.global_position + Vector3(0, 0.35 + 0.75 * big, 0) if root.is_inside_tree() else Vector3.ZERO
	qm.set_shader_parameter("fire", Vector4(mid.x, mid.y, mid.z, 0.7 + 0.9 * big))
	qm.set_shader_parameter("heat", (0.55 + 0.45 * power) * (0.85 + 0.15 * sin(t * 9.0) * sin(t * 3.7)) if on else 0.0)
	qm.set_shader_parameter("still", 1.0 - smoothstep(0.6, 3.0, v.length()))
	var e := root.get_node("Glut") as GPUParticles3D
	e.amount_ratio = clampf(power, 0.1, 1.0)
	e.emitting = on and lead
	var fl := 0.72 + 0.18 * sin(t * 23.0) * sin(t * 7.3 + 1.0) + 0.10 * sin(t * 41.0 + 2.0)
	var l := root.get_node("Schein") as OmniLight3D
	# Ein Vollbrand ist nachts das hellste Licht in der Straße, er muss die Häuser auf beiden Seiten erreichen. Der Kabelbrand am
	# Anfang beleuchtet nur den Wagen und den Asphalt davor
	l.light_energy = 14.0 * power * fl
	l.visible = on
	# ohne Schatten schiene das Feuer durch Haube und Boden: rote Felgen und roter Asphalt unter dem Wagen
	var cast := lead and GameSettings.quality >= 2
	if l.shadow_enabled != cast:                  # auch das bloße Setzen desselben Werts zeichnet die Schattenkarte neu
		l.shadow_enabled = cast
	var haze := root.get_node("Flimmern") as MeshInstance3D
	haze.visible = on and lead and GameSettings.quality > 0
	(haze.mesh as QuadMesh).material.set_shader_parameter("power", clampf(power * 1.4, 0.0, 1.0))
	# Jede Änderung von Ort oder Reichweite lässt Godot die Schattenkarte neu zeichnen, mit allen Wagen und Häusern im Umkreis:
	# neben vier Wagen 57 Aufrufe und 0,8 Mio. Dreiecke je Bild. Zwanzigmal in der Sekunde genügt, die Helligkeit flackert weiter
	if absf(t - float(root.get_meta("shone", -1.0))) < SHINE:
		return
	root.set_meta("shone", t)
	var far := snappedf(lerpf(6.0, 17.0, power), 0.5)
	if not is_equal_approx(l.omni_range, far):
		l.omni_range = far
	# die hellste Stelle wandert durch die Flammen, dadurch tanzen die Schatten
	l.position = Vector3(0.22 * sin(t * 5.1) * sin(t * 1.7), 0.80 + 0.45 * power + 0.10 * sin(t * 6.7 + 0.6), 0.16 * sin(t * 4.3 + 2.0))
