class_name PlayerCar
extends RigidBody3D
## Spielerfahrzeug: Raycast-Fahrwerk (Feder/Dämpfer, mehrere Strahlen je Rad), Reifenreibung mit Reibkreis,
## Motorkennlinie mit Automatikgetriebe (Kickdown), ABS/Traktions-/Stabilitätskontrolle, Handbremse, Lichter.
## Kennwerte prüfen: godot --headless --fixed-fps 90 --path . -s res://scripts/dev/physics_bench.gd

# Geometrie (Taxi-Modell taxi_limousine.glb: Radstand 2,96 m, Spur 1,62 m; die Radpositionen selbst kommen aus den
# Wheel_*-Knoten des Modells)
const WHEELBASE := 2.96
const WHEEL_R := 0.345
const HUB_REST := 0.345         # Radmitte über Boden im Ruhezustand
const SUSP_REST := 0.26         # Länge Strahlursprung -> Radmitte in Ruhe
const SUSP_DROOP := 0.20        # zusätzlicher Ausfederweg
# Fahrwerk „GTA-4/BeamNG-Gefühl“: weicher (1,4 Hz statt 1,85 Hz), sichtbare Gewichtsverlagerung (Wanken ~4°/g,
# Eintauchen beim Bremsen, Aufbäumen beim Anfahren), getrennte Zug-/Druckstufe. Vorspannung hält die Fahrhöhe.
const MASS := 1650.0            # kg fahrfertig (obere Mittelklasse)
const SPRING_K := 32000.0       # N/m je Rad -> Aufbaueigenfrequenz ~1,4 Hz
const SPRING_PRE := 0.057       # Vorspannweg (m): statischer Einfederweg bleibt wie beim alten 52-kN-Fahrwerk
const DAMP_BUMP := 2450.0       # Druckstufe (Einfedern)  ζ ≈ 0,34
const DAMP_REB := 3850.0        # Zugstufe (Ausfedern)    ζ ≈ 0,53
const DAMP_KNEE := 0.30         # m/s: darüber öffnet der Dämpfer (degressiv) -> Bordsteine schlagen nicht durch
const DAMP_HIGH := 0.35         # Steigung der Kennlinie oberhalb des Knicks (Anteil)
const BUMP_START := 0.14        # Anschlagpuffer ab diesem Einfederweg (7 cm Federweg ab Ruhelage)
const ARB_F := 8500.0           # Wankstütze vorn  (vorn steifer -> sicheres Untersteuern im Grenzbereich)
const ARB_R := 3200.0           # Wankstütze hinten
# Reifenaufstandsfläche: mehrere Strahlen längs unter dem Rad. Jeder Strahl begrenzt die Radmitte so, dass der
# Radkreis den getroffenen Punkt gerade berührt -> das Rad rollt eine Kante (Bordstein) hinauf statt zu springen.
const RAY_OFFS: Array[float] = [0.0, 0.09, -0.09, 0.17, -0.17, 0.25, -0.25]
const RAY_CLIMB := 0.20         # Hindernisse, die höher über dem Rad-Aufstandspunkt liegen, erklimmt das Rad nicht
const A_AXLE := 1.38            # Schwerpunkt -> Vorderachse (m)
const B_AXLE := 1.58            # Schwerpunkt -> Hinterachse (m)
const RELAX_LEN := 0.35         # Einlauflänge der Seitenkraft (m)
const LAT_GAIN := 0.32       # Seitenführung: kleiner = ruhiger, größer = direkter (zu groß: Zittern)

# Antrieb
const GEARS := [3.35, 2.25, 1.65, 1.28, 1.02, 0.80]
const NGEARS := 6
const REVERSE := 3.3
const FINAL := 3.3
const IDLE_RPM := 850.0
const REDLINE := 6200.0
const KICK_RPM := 5000.0        # Kickdown wählt den niedrigsten Gang unterhalb dieser Drehzahl
const SPEED_LIMIT := 68.0       # m/s (Abregelung 245 km/h; erreichbar sind ~230)
const CRUISE_MIN := 30.0 / 3.6  # Tempomat ab 30 km/h (wie Serienfahrzeuge)
const DRAG_K := 0.40            # 0.5*rho*Cd*A  [N/(m/s)^2]
const ROLL_RES := 140.0         # N
# Reifen
const MU := 1.08
const KAPPA_PEAK := 0.12        # Längsschlupf bei maximaler Kraft
const ALPHA_PEAK := 0.15        # tan(Schlupfwinkel) bei maximaler Seitenkraft (~8.5°)
const I_WHEEL := 1.3            # kg m² (Rad + Bremse)
const I_ENG_REFL := 0.26        # kg m² Motor-Trägheit je Antriebsrad bei Übersetzung 1:1 (wird mit i² skaliert)
const MU_LONG := 1.10           # Längshaftung relativ zur Querhaftung (Reifen übertragen längs etwas mehr)
const BRAKE_FORCE := 21500.0    # N maximale Bremskraft gesamt (≈1,33 g: die Anlage ist stärker als die Reifen, ABS regelt)
const BRAKE_FRONT := 0.66
const HOLD_W := 14.0            # 1/s Eigenkreisfrequenz der Haltefeder im Stand
const STEER_RATIO := 15.0       # Lenkübersetzung Lenkrad : Rad (nur Anzeige im Cockpit)

const HEAD_ENERGY := 46.0      # ein Kegel statt zwei, Helligkeit steckt im Projektorbild
const MODEL_FILE := "taxi_limousine.glb"   # Karosserie; das Cockpit dazu heißt interior/<name>_cockpit.glb

var cockpit: CarCockpit         # Innenraum für die Fahrerperspektive (null, wenn keiner gebaut ist)
var wheels := {}                # "FL" -> {node, local, steer, drive, rear, ...}
var model: Node3D
var _made := {}                 # Rückgabe von CarModel.make (Leuchten)
var paint_mat: ShaderMaterial

var in_throttle := 0.0
var in_brake := 0.0
var in_steer := 0.0
var in_handbrake := false

var steer_angle := 0.0
var gear := 1                    # 0 = Rückwärts, 1..5 vorwärts
var rpm := IDLE_RPM
var speed := 0.0                 # m/s vorwärts (vorzeichenbehaftet)
var grip := 1.0                  # Haftungsfaktor (nass < 1), von main aus der Nässe gesetzt
var world_ref: Node = null       # World (Untergrund je Rad)
var offroad := 0.0               # Anteil der Räder abseits befestigter Flächen
var roughness := 0.0             # Unebenheit des Untergrunds (Kopfsteinpflaster 1.0)
var _surf_t := 0.0
var lights_on := false
var braking := false
var reversing := false
var grounded := 0
var horn_pressed := false
var slip := 0.0
var jitter := 0.0          # Messwert für Testzwecke: Ø Änderung der Quergeschwindigkeit je Physikschritt
var _prev_vlat := 0.0
var _jit_n := 0
var _jit_sum := 0.0
var override_input := false
var _slip_acc := 0.0
var _wheel_roll := {"FL": 0.0, "FR": 0.0, "RL": 0.0, "RR": 0.0}
var _comp := {"FL": 0.0, "FR": 0.0, "RL": 0.0, "RR": 0.0}
var _headlights: Array[SpotLight3D] = []
var _taxi_sign := true
var _shift_cd := 0.0
var _kd_t := 0.0                 # Zeit mit durchgetretenem Gas (Kickdown-Erkennung)
var manual := false
var fuel_l := 45.0                # Tankinhalt (l), TaxiGame verbraucht und betankt
const FUEL_CAP := 60.0
var cruise_on := false            # Tempomat
var cruise_target := 0.0          # m/s
var _cruise_i := 0.0
var _shift_req := 0
var _last_pos := Vector3.ZERO
var _stuck_t := 0.0
var abs_on := true
var abs_active := false
var esp_on := true
var esp_active := false
var tc_active := false
var _torque_cut := 0.0
var engine_health := 1.0
var tc_on := true
var steer_assist := 1.0         # Lenkhilfe (0 = aus, 1 = voll)
var damage: CarDamage
var damage_enabled := true
var _hits: Array = []
var _last_reset_t := -10.0
static var debug := false
var dbg := ""
var _fsum := Vector3.ZERO
var _dbg_contacts := ""
var _prev_v := Vector3.ZERO
var _dbg := {}
var _kappa_rear := 0.0


func setup(paint: Color = Color(0.81, 0.745, 0.63)) -> void:
	mass = MASS
	can_sleep = false
	collision_layer = 2
	collision_mask = 1 | 4
	continuous_cd = true
	linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	linear_damp = 0.0
	angular_damp = 0.5
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, 0.52, -0.10)
	inertia = Vector3(800, 2870, 3090)

	# SCHADEN: Blech rutscht an Mauern und anderen Wagen entlang. Der Reibwert 0,35 ist geschätzt (Blech an Putz oder Blech).
	# Er gilt nur für die Karosserie: Die Reifen sind Strahlen mit eigenem Beiwert (MU)
	var skin := PhysicsMaterial.new()
	skin.friction = CarDamage.GLIDE
	physics_material_override = skin
	var cs1 := CollisionShape3D.new()
	var b1 := BoxShape3D.new()
	b1.size = Vector3(1.82, 0.62, 4.8)       # Karosserie reicht von z = −2,37 (Bug) bis +2,63 (Heck)
	cs1.shape = b1
	cs1.position = Vector3(0, 0.62, 0.13)
	add_child(cs1)
	var cs2 := CollisionShape3D.new()
	var b2 := BoxShape3D.new()
	b2.size = Vector3(1.55, 0.52, 2.4)        # Fahrgastzelle (sitzt bei diesem Modell weiter hinten)
	cs2.shape = b2
	cs2.position = Vector3(0, 1.18, 0.62)
	add_child(cs2)

	var made := CarModel.make(MODEL_FILE, paint, true, 0.0)     # Taxi-Elfenbein ist ein Unilack
	model = made["root"]
	_made = made
	paint_mat = made["paint"]
	add_child(model)
	# Cockpit für die Fahrerperspektive (falls es zum Karosseriemodell eines gibt)
	cockpit = CarCockpit.create(self, MODEL_FILE, model)
	if cockpit:
		add_child(cockpit)
	for k in ["FL", "FR", "RL", "RR"]:
		var w: Node3D = made["wheels"].get(k)
		if w == null:
			continue
		wheels[k] = {
			"node": w,
			"local": Vector3(w.position.x, HUB_REST, w.position.z),
			"steer": k.begins_with("F"),
			"rear": k.begins_with("R"),
			"left": k.ends_with("L"),
			"contact": false,
			"comp": 0.0,
			"omega": 0.0,
			"dmg_grip": 1.0,
		}
	var wl := {}
	for k in wheels:
		wl[k] = wheels[k]["local"]
	damage = CarDamage.new()
	damage.setup(self, model, wl)
	damage.on_change = _apply_damage_effects
	contact_monitor = true
	max_contacts_reported = 8
	# Ein Kegel für beide Scheinwerfer: das Projektorbild trägt die Lichtverteilung (siehe CarModel.beam_texture)
	var sl := SpotLight3D.new()
	sl.position = Vector3(0, 0.66, -2.36)
	sl.spot_range = 75.0
	sl.spot_angle = CarModel.BEAM_ANGLE
	sl.spot_angle_attenuation = 0.4
	sl.spot_attenuation = 0.6       # flacher als in der Natur: Neben Laternen wäre die Fahrbahn sonst nicht sichtbar heller
	sl.light_energy = 0.0
	sl.light_color = Color(1.0, 0.95, 0.87)
	sl.light_projector = CarModel.beam_texture()
	sl.light_volumetric_fog_energy = 0.15      # sonst steht vor der Haube eine graue Wolke im Dunst
	sl.shadow_enabled = true
	sl.shadow_bias = 0.04
	sl.visible = false
	add_child(sl)
	_headlights.append(sl)


func _torque(r: float) -> float:
	## Taxi der oberen Mittelklasse (Vorbild E 220 d: 143 kW, 1,8 t = 80 W/kg) auf die 1650 kg des Modells
	## umgerechnet: ~125 kW ab 3400/min, 0–100 in ~8 s, Spitze ~230 km/h (Prüfstand: physics_bench.gd A und J)
	if r < 1100.0:
		return lerpf(190.0, 330.0, clampf((r - 700.0) / 400.0, 0.0, 1.0))
	if r < 3400.0:
		return 350.0
	return lerpf(350.0, 192.0, clampf((r - 3400.0) / 2800.0, 0.0, 1.0))


static func _tire_curve(s: float) -> float:
	## Normierte Reifenkennlinie nach Pacejka (Spitze bei s = 1). Straßenreifen: nach der Spitze nur flacher
	## Abfall (s=2: 0.97, s=3: 0.94, Grenzwert 0.85) -> kein "Abreißen" in den Dauerdrift.
	var x := 2.86 * s
	return sin(1.35 * atan(x - 0.3 * (x - atan(x))))


func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	# Einschläge einsammeln (Verformung passiert später im Render-Frame)
	var n := state.get_contact_count()
	if debug:
		var sumi := Vector3.ZERO
		for j in n:
			sumi += state.get_contact_impulse(j)
		_dbg_contacts = "contacts=%d imp=%.0f" % [n, sumi.length()]
	for i in n:
		var col := state.get_contact_collider_object(i)
		if col is AICar:
			_vehicle_contact(state, i, col, (col as AICar).mass_kg())
		elif col is StaticBody3D and (col as Node).has_meta("parked_owner"):
			_vehicle_contact(state, i, col, 1250.0)
		elif col is DamageWreck:
			_wreck_contact(state, i, col as DamageWreck)
	var dv_max := 0.0
	for i in n:
		dv_max = maxf(dv_max, state.get_contact_impulse(i).length() / mass)
	if dv_max > 0.8 and impact_events.size() < 8:
		impact_events.append(dv_max)
	if dv_max > 0.8:
		cam_kick = maxf(cam_kick, dv_max)
	for i in n:
		var dv := state.get_contact_impulse(i).length() / mass
		if dv >= 1.5:
			_crash_rumble = maxf(_crash_rumble, clampf(dv / 9.0, 0.25, 1.0))
		if not damage_enabled or damage == null or damage.busy():
			continue
		# Fester Gegner: der Wagen schiebt sich über mehrere Physikschritte hinein, das rechnet CarDamage. Fahrzeuge
		# laufen über _vehicle_contact.
		var col := state.get_contact_collider_object(i)
		# AICar ist auch ein AnimatableBody3D, deshalb zuerst prüfen. Bäume haben keinen Knoten, col ist dann null
		if col is AICar or col is RigidBody3D or (col != null and (col as Node).has_meta("parked_owner")):
			continue
		if col is AnimatableBody3D:
			_tram_contact(state, i, col as AnimatableBody3D)
			continue
		var cp: Vector3 = state.get_contact_local_position(i)
		var cn := state.get_contact_local_normal(i)
		if absf(cn.y) > 0.6:
			continue                         # Boden, Bordstein, Rampe
		if cn.dot(state.transform * center_of_mass - cp) < 0.0:
			cn = -cn
		damage.contact(cp, cn, _v_before, _w_before)
		if dv > 2.0 and _burst_req.size() < 4:
			_burst_req.append([cp, dv])
	_v_before = state.linear_velocity
	_w_before = state.angular_velocity


var _rumble_t := 0.0
var _crash_rumble := 0.0
var _rr_extra := 0.0
var impact_events: Array = []
var cam_kick := 0.0              # Stoßstärke für die Kamera (CamRig liest und setzt zurück)
var _v_before := Vector3.ZERO    # Geschwindigkeit vor dem letzten Physikschritt (Stoßberechnung)
var _w_before := Vector3.ZERO
var _veh_cd := {}


## Stoß mit einer Bahn: sie weicht nicht aus und wird nicht langsamer, deshalb zählt das Tempo gegeneinander. Die Bewegung
## rechnet der Löser, hier entsteht das Blech auf beiden Seiten.
func _tram_contact(state: PhysicsDirectBodyState3D, i: int, tram: AnimatableBody3D) -> void:
	var key := tram.get_instance_id()
	var now := Time.get_ticks_msec()
	if int(_veh_cd.get(key, 0)) > now or _hits.size() >= 4:
		return
	var cp := state.get_contact_collider_position(i)
	var n := state.get_contact_local_normal(i)
	n.y = 0.0
	if n.length() < 0.3:
		return
	n = n.normalized()
	if n.dot(state.transform * center_of_mass - cp) < 0.0:
		n = -n
	var closing := (state.get_contact_collider_velocity_at_position(i) - _v_before).dot(n)
	if closing < 1.6:
		return
	_veh_cd[key] = now + 400
	_hits.append({"pos": state.transform.affine_inverse() * cp, "dir": state.transform.basis.inverse() * n, "v": closing, "m": mass, "rub": Color(0.62, 0.47, 0.05), "foe": CarDamage.HARD_TRAM})
	CarDamage.of_tram(tram).call_deferred("strike", tram.global_transform.affine_inverse() * cp, tram.global_transform.basis.inverse() * -n, closing, mass, CarDamage.paint_of(self))


## Stoß gegen ein schon verunglücktes, frei bewegliches Fahrzeug: die Bewegung rechnet der Löser, hier nur das Blech
func _wreck_contact(state: PhysicsDirectBodyState3D, i: int, w: DamageWreck) -> void:
	var key := w.get_instance_id()
	var now := Time.get_ticks_msec()
	if not damage_enabled or int(_veh_cd.get(key, 0)) > now or _hits.size() >= 4:
		return
	var p := CarDamage.push(state, i, self, _v_before, _w_before, w.global_transform * w.center_of_mass, w.linear_velocity, w.mass)
	if p.is_empty() or p["v"] < 1.6:
		return
	_veh_cd[key] = now + 400
	var inv := state.transform.affine_inverse()
	_hits.append({"pos": inv * (p["at"] as Vector3), "dir": inv.basis * (p["n"] as Vector3), "v": p["v"], "m": p["m"], "rub": CarDamage.paint_of(w)})


func _vehicle_contact(state: PhysicsDirectBodyState3D, i: int, col: Object, m2: float) -> void:
	## Stoß gegen ein kinematisches KI-Auto bzw. geparktes Auto: der Löser reagiert wie gegen eine Wand (unendliche
	## Masse) und meldet dafür keinen brauchbaren Impuls. Deshalb hier der Stoß entlang der Kontaktnormalen nach
	## Impulserhaltung (teilelastisch, e = 0,15) aus den Geschwindigkeiten VOR dem Kontakt; das andere Fahrzeug
	## bekommt seinen Anteil und wird zum Physikkörper.
	var key := col.get_instance_id()
	var now := Time.get_ticks_msec()
	if _veh_cd.get(key, 0) > now:
		return
	var other_pos: Vector3
	var other_v := Vector3.ZERO
	var shape_node: Node = null
	if col is AICar:
		other_pos = (col as AICar).world_pos()
		other_v = (col as AICar).velocity()
	else:
		var body := col as CollisionObject3D
		var sidx := state.get_contact_collider_shape(i)
		var owner_id := body.shape_find_owner(sidx)
		shape_node = body.shape_owner_get_owner(owner_id) as Node
		other_pos = (shape_node as Node3D).global_position if shape_node is Node3D else body.global_position
	var p := CarDamage.push(state, i, self, _v_before, _w_before, other_pos, other_v, m2)
	if p.is_empty() or p["v"] < 0.8:
		return
	_veh_cd[key] = now + 400
	var n: Vector3 = p["n"]                          # vom anderen Fahrzeug zu mir
	var cp: Vector3 = p["at"]
	var closing: float = p["v"]                      # > 0: wir nähern uns
	var j: float = 1.15 * closing * float(p["m"])
	CarDamage.bounce(state, self, _v_before, _w_before, p, j)
	if OS.has_environment("DRESDEN_TRACE"):
		print("STOSS mit %s closing %.1f, wirksame Masse %.0f kg, Tempo %s -> %s, Drehrate %.2f" % [col.get_class(), closing, p["m"], str(_v_before), str(state.linear_velocity), state.angular_velocity.y])
	var dv_other := -n * j / m2
	var w_y: float = float(p["spin2"]) * j
	CarDamage.note(cp, p["m"])
	if impact_events.size() < 8:
		impact_events.append(closing)
	cam_kick = maxf(cam_kick, closing)
	_burst(cp, closing)
	if damage_enabled and _hits.size() < 4:
		_hits.append({"pos": state.transform.affine_inverse() * cp, "dir": state.transform.basis.inverse() * n, "v": closing, "m": p["m"], "rub": CarDamage.paint_of(col) if col is AICar else Color(0.42, 0.41, 0.39), "foe": CarDamage.hard_of(col) if col is AICar else 1.0})
	if col is AICar:
		(col as AICar).player_impact(dv_other, w_y, cp, n)
	elif shape_node != null:
		var owner_obj: Object = (col as Node).get_meta("parked_owner")
		if owner_obj != null and owner_obj.has_method("knock"):
			owner_obj.call_deferred("knock", shape_node, other_v + dv_other, w_y)


var _burst_req: Array = []        # [Weltpunkt, Stoßstärke] aus dem Physikschritt
var _burst_pool: Array = []       # wiederverwendete Partikelgeber
var _burst_i := 0
var coolant := 1.0                # Kühlmittelstand 0..1 (läuft nach Frontschaden aus)
var engine_temp := 0.35           # 0 kalt .. 1 kocht
var engine_dead := false
var _engine_msg := 0
var engine_note := ""             # Hinweis für die Anzeige ("Motor überhitzt", "Motor ausgefallen")


func _burst(world_p: Vector3, strength: float) -> void:
	## Funken und Splitter am Aufprallpunkt (Stoßstärke in m/s)
	if strength < 2.0:
		return
	if _burst_pool.size() < 4:
		var cp3 := CPUParticles3D.new()
		cp3.emitting = false
		cp3.one_shot = true
		cp3.explosiveness = 0.95
		cp3.lifetime = 0.9
		cp3.direction = Vector3.UP
		cp3.spread = 75.0
		cp3.gravity = Vector3(0, -9.8, 0)
		cp3.damping_min = 0.6
		cp3.damping_max = 1.6
		cp3.scale_amount_min = 0.5
		cp3.scale_amount_max = 1.3
		var bm := BoxMesh.new()
		bm.size = Vector3(0.035, 0.035, 0.11)
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.vertex_color_use_as_albedo = true
		bm.material = mat
		cp3.mesh = bm
		var ramp := Gradient.new()
		ramp.set_color(0, Color(1.0, 0.85, 0.45))
		ramp.set_color(1, Color(0.9, 0.3, 0.05, 0.0))
		cp3.color_ramp = ramp
		cp3.top_level = true
		add_child(cp3)
		_burst_pool.append(cp3)
	var p: CPUParticles3D = _burst_pool[_burst_i % _burst_pool.size()]
	_burst_i += 1
	p.global_position = world_p
	p.amount = clampi(int(strength * 7.0), 10, 70)
	p.initial_velocity_min = 1.5 + strength * 0.25
	p.initial_velocity_max = 3.0 + strength * 0.7
	p.restart()
	p.emitting = true


func _engine_think(delta: float) -> void:
	## Kühler: ab deutlichem Frontschaden läuft Kühlmittel aus; ohne Kühlung steigt die Motortemperatur mit der
	## Last, der Motor verliert Leistung und fällt bei Überhitzung aus (F5 repariert).
	if damage == null or not damage_enabled:
		return
	if damage.total <= 0.0 and damage.mech.fire <= 0.0:
		return
	var m := damage.mech
	m.step(delta, clampf(absf(in_throttle) * 0.7 + rpm / 9000.0, 0.0, 1.2), absf(speed))
	coolant = m.coolant
	engine_temp = m.temp
	engine_dead = m.dead
	engine_health = m.health
	if m.stage != _engine_msg:
		_engine_msg = m.stage
		engine_note = ["", "Kühlmittel läuft aus", "Motor überhitzt, bitte anhalten", "Motor ausgefallen (F5 = reparieren)", "Motorbrand (F5 = reparieren)"][m.stage]
	for k in wheels:
		var w: Dictionary = wheels[k]
		w["dmg_grip"] = m.grip(k)
		if w["contact"] or w.get("broken", false):
			m.wheel_sparks(delta, k, w["pos"] if w.has("pos") else global_transform * (w["local"] as Vector3), linear_velocity)


func _process(delta: float) -> void:
	_update_rumble(delta)
	_engine_think(delta)
	while not _burst_req.is_empty():
		var br: Array = _burst_req.pop_back()
		_burst(br[0], float(br[1]) * 1.6)
	if damage == null:
		return
	if not _hits.is_empty():
		var h: Dictionary = _hits.pop_front()
		damage.strike(h["pos"], h["dir"], h["v"], h["m"], h["rub"], h.get("foe", 1.0))


func _update_rumble(delta: float) -> void:
	## Vibration (Steam Controller: Haptik): Reifenschlupf/ABS schwach, Zusammenstoß stark.
	_rumble_t -= delta
	if _rumble_t > 0.0:
		return
	_rumble_t = 0.08
	if get_tree().paused or Input.get_connected_joypads().is_empty():
		return
	var weak := clampf((slip - 1.5) / 6.0, 0.0, 0.6)
	if abs_active:
		weak = maxf(weak, 0.35)
	if grounded < 4 and grounded > 0:
		weak = maxf(weak, 0.15)
	if roughness > 0.0:
		weak = maxf(weak, roughness * clampf(absf(speed) / 12.0, 0.0, 1.0) * 0.3)
	var strong := _crash_rumble
	_crash_rumble = maxf(_crash_rumble - 0.35, 0.0)
	if weak > 0.02 or strong > 0.02:
		Controls.vibrate(weak, strong, 0.12)


func _apply_damage_effects() -> void:
	for k in wheels:
		var w: Dictionary = wheels[k]
		w["dmg_grip"] = damage.mech.grip(k)
		w["broken"] = bool(damage.wheel_lost[k])
		(w["node"] as Node3D).visible = not w["broken"]


func repair() -> void:
	if damage:
		damage.repair()
		_apply_damage_effects()
		engine_health = 1.0
		coolant = 1.0
		engine_temp = 0.35
		engine_dead = false
		engine_note = ""
		_engine_msg = 0


## Abgestellt: Der Fahrer ist ausgestiegen (main.gd). Motor aus, Handbremse zu, die Tasten steuern jetzt die Spielfigur.
var parked := false
var honk_t := 0.0                # kurzes Hupen beim Taxiruf (s)


func _read_input(delta: float) -> void:
	if override_input:
		return
	if parked:
		in_throttle = 0.0
		in_brake = 0.0
		in_steer = move_toward(in_steer, 0.0, 2.0 * delta)
		in_handbrake = true
		cruise_on = false
		honk_t = maxf(honk_t - delta, 0.0)
		horn_pressed = honk_t > 0.0
		return
	var st := Input.get_axis("steer_left", "steer_right")
	in_steer = move_toward(in_steer, steer_curve(st), steer_rate(st, in_steer, absf(speed)) * delta)
	var th := Input.get_action_strength("throttle")
	var br := Input.get_action_strength("brake")
	in_throttle = move_toward(in_throttle, pedal_curve(th, 1.25), pedal_rate(th, in_throttle, 5.0, 9.0) * delta)
	in_brake = move_toward(in_brake, pedal_curve(br, 1.5), pedal_rate(br, in_brake, 4.5, 12.0) * delta)
	in_handbrake = Input.is_action_pressed("handbrake")
	horn_pressed = Input.is_action_pressed("horn")
	# LB gehalten + A/X/Y/B wählt Taxi-Aufträge (TaxiGame) – dann nicht schalten
	var combo := Input.is_action_pressed("look_back")
	if Input.is_action_just_pressed("gear_up") and not combo:
		_shift_req = 1
	if Input.is_action_just_pressed("gear_down") and not combo:
		_shift_req = -1
	if Input.is_action_just_pressed("toggle_manual"):
		manual = not manual
	_cruise(delta)


static func steer_curve(st: float) -> float:
	## Gamepad-Stick -> Lenkwunsch: feinfühlig um die Mitte (Exponent 1,45), voller Einschlag außen.
	## Tastatur (0 oder ±1) bleibt unverändert.
	if absf(st) > 0.98 or st == 0.0:
		return signf(st)
	return signf(st) * pow(absf(st), 1.45)


static func steer_rate(st: float, cur: float, v: float) -> float:
	## Geschwindigkeit, mit der der Lenkwunsch der Eingabe folgt (1/s).
	## Stick: nahezu direkt (kurze Glättung gegen Zittern). Tastatur: zügiger Aufbau in der Stadt (voll in 0,25 s),
	## bei hohem Tempo ruhiger (130 km/h: 0,45 s); Zurücklenken zur Mitte immer schneller als Einlenken.
	var digital := absf(st) > 0.98 or st == 0.0
	if not digital:
		return 12.0
	var back := st == 0.0 or signf(st) != signf(cur)
	if back:
		return 6.5
	return lerpf(4.2, 2.2, clampf((v - 14.0) / 22.0, 0.0, 1.0))


static func pedal_curve(x: float, expo: float) -> float:
	## Trigger -> Pedalstellung: leicht progressiv (feine Dosierung am Anfang). Taste (0/1) unverändert.
	if x <= 0.0 or x >= 0.98:
		return clampf(x, 0.0, 1.0)
	return pow(x, expo)


static func pedal_rate(x: float, cur: float, up_digital: float, down: float) -> float:
	## Trigger folgen fast direkt; Tasten bauen das Pedal über ~0,2 s auf und lassen schneller los.
	if x > 0.0 and x < 0.98:
		return 14.0
	return up_digital if x > cur else down


func _cruise(delta: float) -> void:
	## Tempomat: hält die gesetzte Geschwindigkeit über das Gas (PI-Regler, bremst nicht aktiv – bergab nur
	## Motorbremse). Aus bei Bremse/Handbremse, im Rückwärtsgang oder unter 20 km/h. Mehr Gas vom Fahrer übersteuert.
	if Input.is_action_just_pressed("cruise"):
		if cruise_on:
			cruise_on = false
		elif speed >= CRUISE_MIN and gear >= 1:
			cruise_on = true
			cruise_target = roundf(speed * 3.6) / 3.6
			_cruise_i = in_throttle
	if not cruise_on:
		return
	if Input.is_action_just_pressed("cruise_up"):
		cruise_target = minf((floorf(cruise_target * 3.6 / 5.0 + 0.01) + 1.0) * 5.0 / 3.6, 200.0 / 3.6)
	if Input.is_action_just_pressed("cruise_down"):
		cruise_target = maxf((ceilf(cruise_target * 3.6 / 5.0 - 0.01) - 1.0) * 5.0 / 3.6, CRUISE_MIN)
	if Input.get_action_strength("brake") > 0.08 or in_handbrake or gear < 1 or speed < 20.0 / 3.6:
		cruise_on = false
		return
	in_throttle = maxf(in_throttle, cruise_throttle(delta))


func cruise_throttle(delta: float) -> float:
	## Gasstellung des Tempomat-Reglers (PI mit begrenztem I-Anteil)
	var err := cruise_target - speed
	if absf(err) < 3.0:
		_cruise_i = clampf(_cruise_i + err * 0.12 * delta, 0.0, 1.0)
	return clampf(err * 0.35 + _cruise_i, 0.0, 1.0)


func _physics_process(delta: float) -> void:
	_read_input(delta)
	Breakables.check(self, delta)
	if damage:
		damage.resolve()                 # Schaden: anstehenden Aufprall beginnen, bevor die Fahrkräfte rechnen
	_slip_acc = 0.0
	var space := get_world_3d().direct_space_state
	var up_body := global_transform.basis.y
	var fwd_body := -global_transform.basis.z
	var com_world := global_transform * center_of_mass
	var v_cm := linear_velocity
	speed = v_cm.dot(fwd_body)
	var spd_abs := absf(speed)

	# Eingaben -> Motor/Bremse
	var throttle := in_throttle
	var brake := in_brake
	reversing = false
	if brake > 0.05 and throttle < 0.05 and speed < 1.2:
		reversing = true
		throttle = brake
		brake = 0.0
	elif throttle > 0.05 and brake < 0.05 and gear == 0:
		if speed > -1.2:
			gear = 1
		else:
			# rollt noch rückwärts: Gas wirkt als Bremse bis zum Stillstand (Gegenstück zu „Bremse im Stand = rückwärts“)
			brake = throttle
			throttle = 0.0
	braking = brake > 0.05

	# Lenkwinkel (geschwindigkeitsabhängig, griplimitiert)
	var wb := WHEELBASE
	var max_a := atan(10.0 * wb / maxf(spd_abs * spd_abs, 1.0)) * 2.3
	max_a = clampf(max_a, deg_to_rad(2.5), deg_to_rad(34.0))
	var target := -in_steer * max_a   # +Y-Drehung = nach links, daher Vorzeichen umkehren
	# Lenkhilfe (wie GTA/Rennspiele): Lenkwinkel so begrenzen, dass der Schräglauf vorn den Haftungsgipfel nicht
	# überschreitet. Das Fenster richtet sich nach der tatsächlichen Bewegungsrichtung der Vorderachse ->
	# bricht das Heck aus, wird automatisch gegengelenkt.
	if steer_assist > 0.0 and spd_abs > 4.0:
		var bx := global_transform.basis
		var vx_b := -linear_velocity.dot(bx.z)
		var vy_b := linear_velocity.dot(bx.x)
		var r_b := angular_velocity.dot(bx.y)
		var th_f := atan2(vy_b - r_b * A_AXLE, maxf(absf(vx_b), 1.0))
		var a_lim := atan(ALPHA_PEAK) * 1.08
		var lo := -a_lim - th_f
		var hi := a_lim - th_f
		var w_as := clampf((spd_abs - 4.0) / 5.0, 0.0, 1.0) * steer_assist
		target = lerpf(target, clampf(target, lo, hi), w_as)
	if damage:
		target += damage.pull(spd_abs)
	var rate := 3.2 if absf(target) > absf(steer_angle) else 5.5
	steer_angle = move_toward(steer_angle, target, rate * delta * (0.35 + 0.65 * (1.0 - clampf(spd_abs / 40.0, 0.0, 0.8))))

	# --- Antriebsstrang -----------------------------------------------------
	if reversing:
		gear = 0
	var ratio: float = REVERSE if gear == 0 else GEARS[gear - 1]
	var om_rl: float = wheels["RL"]["omega"] if wheels.has("RL") else 0.0
	var om_rr: float = wheels["RR"]["omega"] if wheels.has("RR") else 0.0
	var w_rear := 0.5 * (absf(om_rl) + absf(om_rr))
	var rpm_w := w_rear * ratio * FINAL * 9.5493
	var launch := clampf(1.0 - spd_abs / 4.5, 0.0, 1.0)
	var free_rpm := lerpf(IDLE_RPM, IDLE_RPM + throttle * 3000.0, launch)
	rpm = lerpf(rpm, maxf(rpm_w, free_rpm), clampf(delta * 16.0, 0.0, 1.0))
	rpm = clampf(rpm, IDLE_RPM * 0.8, REDLINE + 200.0)
	_shift_cd -= delta
	_torque_cut = maxf(_torque_cut - delta, 0.0)
	if gear >= 1 and _shift_cd <= 0.0 and not manual:
		# Schaltkennfeld: bei wenig Gas früh hoch (Stadt 50 km/h im 4., Landstraße 100 im 6. Gang bei ~2000/min),
		# mit mehr Gas später; Rückschaltschwelle liegt immer unter der Drehzahl nach dem Hochschalten (kein Pendeln)
		var up_rpm := 2000.0 + 3700.0 * pow(throttle, 1.3)
		var dn_rpm := 1050.0 + throttle * 1500.0
		# Kickdown: bei durchgetretenem Gas direkt in den niedrigsten Gang, der unter KICK_RPM bleibt
		# (ein Schaltvorgang über mehrere Gänge wie bei einer Wandlerautomatik)
		# Erst nach 0,3 s Vollgas (ein kurzer Tastendruck schaltet nicht zurück), in den 1. Gang nur unter 25 km/h.
		var kd_gear := gear
		_kd_t = _kd_t + delta if (throttle > 0.92 and not reversing) else 0.0
		if _kd_t > 0.3:
			var g_min := 1 if spd_abs < 7.0 else 2
			while kd_gear > g_min and rpm_w * GEARS[kd_gear - 2] / GEARS[gear - 1] < KICK_RPM:
				kd_gear -= 1
		if kd_gear < gear:
			gear = kd_gear
			_shift_cd = 0.6
			_torque_cut = 0.16
		elif gear < NGEARS and rpm_w > up_rpm and rpm_w * GEARS[gear] / GEARS[gear - 1] > 1200.0:
			gear += 1
			_shift_cd = 0.4
			_torque_cut = 0.14
		elif gear > 1 and rpm_w < dn_rpm and rpm_w * GEARS[gear - 2] / GEARS[gear - 1] < 5600.0:
			gear -= 1
			_shift_cd = 0.3
			_torque_cut = 0.08
	if _shift_req != 0:
		if not manual:
			manual = true
		if not reversing and _shift_cd <= 0.0:
			if _shift_req > 0 and gear < NGEARS:
				gear = gear + 1 if gear > 0 else 1
				_shift_cd = 0.2
				_torque_cut = 0.12
			elif _shift_req < 0 and gear > 1:
				gear -= 1
				_shift_cd = 0.2
				_torque_cut = 0.1
		_shift_req = 0
	if manual and gear >= 1 and rpm_w < 700.0 and spd_abs < 2.5 and gear > 1:
		gear = 1
	var te := _torque(rpm) * throttle * engine_health
	if tc_on:
		te *= clampf(1.0 - maxf(_kappa_rear - 0.085, 0.0) * 20.0, 0.05, 1.0)
	if rpm > REDLINE or _torque_cut > 0.0 or spd_abs > SPEED_LIMIT or fuel_l <= 0.0:
		te = 0.0
	var eb := 0.0
	if throttle < 0.15 and launch < 0.6 and gear >= 1:
		eb = -(28.0 + 0.010 * rpm) * (1.0 - throttle / 0.15)
	var t_total := (te + eb) * ratio * FINAL * 0.9
	if reversing:
		t_total = -t_total * 0.7
		if speed < -9.0:
			t_total = 0.0

	# Bremsmomente
	var brk_front := 0.0
	var brk_rear := 0.0
	if braking:
		brk_front = brake * BRAKE_FORCE * BRAKE_FRONT * 0.5 * WHEEL_R
		brk_rear = brake * BRAKE_FORCE * (1.0 - BRAKE_FRONT) * 0.5 * WHEEL_R

	# Aero
	if spd_abs > 0.3:
		apply_central_force(-v_cm.normalized() * (DRAG_K * v_cm.length_squared() + ROLL_RES * minf(spd_abs, 1.0)))
	apply_central_force(-up_body * v_cm.length_squared() * 0.35)

	# --- Fahrwerk und Reifenkräfte --------------------------------------------
	grounded = 0
	abs_active = false
	tc_active = false
	var comps: Dictionary = {}
	var loads: Dictionary = {}
	for k in wheels:
		var w: Dictionary = wheels[k]
		var local: Vector3 = w["local"]
		var origin := global_transform * (local + Vector3(0, SUSP_REST, 0))
		var ray_len := SUSP_REST + SUSP_DROOP + WHEEL_R
		var roll_dir := fwd_body.rotated(up_body, steer_angle) if w["steer"] else fwd_body
		var q := PhysicsRayQueryParameters3D.create(origin, origin - up_body * ray_len, 1)
		q.exclude = [get_rid()]
		# kleinste zulässige Strecke Strahlursprung -> Radmitte über alle Strahlen der Aufstandsfläche
		var best := INF
		var best_n := up_body
		var n0 := Vector3.ZERO
		var prev_c: float = w["comp"]
		for ri in RAY_OFFS.size():
			var d: float = RAY_OFFS[ri]
			var o := origin + roll_dir * d
			q.from = o
			q.to = o - up_body * ray_len
			var hit := space.intersect_ray(q)
			if hit.is_empty():
				continue
			var l := o.distance_to(hit["position"]) - sqrt(WHEEL_R * WHEEL_R - d * d)
			if ri == 0:
				n0 = hit["normal"]
			elif SUSP_REST - l > maxf(prev_c, 0.0) + RAY_CLIMB:
				continue                       # Mauer/hohe Kante vor dem Rad: nicht erklimmen
			if l < best:
				best = l
				best_n = hit["normal"]
		var c := -SUSP_DROOP
		if best <= SUSP_REST + SUSP_DROOP:
			c = SUSP_REST - best
			c -= damage.flat_drop(k) if damage != null else 0.0      # SCHADEN: platter Reifen, die Ecke sinkt ab
			w["contact"] = true
			w["pos"] = origin - up_body * (best + WHEEL_R)
			w["normal"] = n0 if n0 != Vector3.ZERO else best_n
		else:
			w["contact"] = false
		comps[k] = c
		loads[k] = 0.0
	# Untergrund je Rad (alle 0,1 s): Reibwert und Rollwiderstand
	_surf_t -= delta
	if _surf_t <= 0.0 and world_ref != null:
		_surf_t = 0.1
		var off := 0.0
		var rr := 0.0
		var rough := 0.0
		for k in wheels:
			var w: Dictionary = wheels[k]
			var wp: Vector3 = w["pos"] if w["contact"] else global_transform * (w["local"] as Vector3)
			var sf: Vector3 = world_ref.surface_at(wp.x, wp.z)
			w["surf"] = sf.x
			rr += sf.y
			rough += sf.z
			if sf.x < 0.95:
				off += 1.0
		offroad = off / maxf(float(wheels.size()), 1.0)
		roughness = rough / maxf(float(wheels.size()), 1.0)
		_rr_extra = rr / maxf(float(wheels.size()), 1.0)
	if spd_abs > 0.4 and _rr_extra > 0.0:
		apply_central_force(-v_cm.normalized() * mass * 9.81 * _rr_extra * minf(spd_abs, 3.0) / 3.0)
	var arb_f: float = ARB_F * (comps.get("FL", 0.0) - comps.get("FR", 0.0))
	var arb_r: float = ARB_R * (comps.get("RL", 0.0) - comps.get("RR", 0.0))
	var omega_avg_rear := 0.5 * (om_rl + om_rr)
	var kappa_acc := 0.0
	var kappa_n := 0
	for k in wheels:
		var w: Dictionary = wheels[k]
		var c: float = comps[k]
		var prev: float = w["comp"]
		var c_vel := (c - prev) / delta
		w["comp"] = c
		_comp[k] = c
		var rear: bool = w["rear"]
		var om: float = w["omega"]
		if w.get("broken", false):
			w["contact"] = false
		var t_drive := 0.0
		if rear:
			var other: float = om_rr if k == "RL" else om_rl
			t_drive = t_total * 0.5 + clampf((other - om) * 40.0, -350.0, 350.0)
		var t_brk: float = brk_rear if rear else brk_front
		if in_handbrake and rear:
			t_brk = maxf(t_brk, 3600.0)
		var iw := I_WHEEL + (I_ENG_REFL * ratio * ratio * FINAL * FINAL * 0.5 if rear and gear >= 1 and absf(t_total) > 1.0 else 0.0)
		if not w["contact"]:
			var om_air := om + delta * t_drive / iw
			if t_brk > 0.0:
				var dec_a := delta * t_brk / iw
				om_air = 0.0 if absf(om_air) <= dec_a else om_air - signf(om_air) * dec_a
			w["omega"] = om_air * (1.0 - 0.2 * delta)
			_wheel_roll[k] = _wheel_roll[k] + w["omega"] * delta
			continue
		grounded += 1
		var n: Vector3 = w["normal"]
		var pos: Vector3 = w["pos"]
		var arb := 0.0
		if k.begins_with("F"):
			arb = arb_f if k.ends_with("L") else -arb_f
		else:
			arb = arb_r if k.ends_with("L") else -arb_r
		var bump := maxf(c - BUMP_START, 0.0)
		# Druckstufe degressiv (schnelle Stöße – Bordstein – öffnen den Dämpfer), Zugstufe linear (kein Nachspringen)
		var damp := DAMP_REB * c_vel
		if c_vel > 0.0:
			damp = DAMP_BUMP * (c_vel if c_vel < DAMP_KNEE else DAMP_KNEE + (c_vel - DAMP_KNEE) * DAMP_HIGH)
		var fs := maxf(SPRING_K * maxf(c + SPRING_PRE, 0.0) + 90000.0 * bump + 2.0e6 * bump * bump + damp + arb, 0.0)
		fs = minf(fs, 30000.0)
		loads[k] = fs
		var wv := v_cm + angular_velocity.cross(pos - com_world)
		var f_dir := fwd_body
		if w["steer"]:
			f_dir = f_dir.rotated(up_body, steer_angle)
		f_dir = (f_dir - n * f_dir.dot(n)).normalized()
		var s_dir := f_dir.cross(n).normalized()
		var vf := wv.dot(f_dir)
		var vs := wv.dot(s_dir)
		_slip_acc += absf(vs)
		# Schlupf
		var kappa := (om * WHEEL_R - vf) / maxf(absf(vf), 2.5)
		var alpha_raw := vs / maxf(absf(vf), 3.5)
		# Einlaufverhalten: Seitenkraft baut sich über ~RELAX_LEN Rollweg auf (glättet, verhindert Zittern)
		var a_prev: float = w.get("alpha_f", alpha_raw)
		var alpha := a_prev + (alpha_raw - a_prev) * clampf(absf(vf) * delta / RELAX_LEN + 0.12, 0.0, 1.0)
		w["alpha_f"] = alpha
		var sk := kappa / KAPPA_PEAK
		var sa := alpha / ALPHA_PEAK
		var sl := sqrt(sk * sk + sa * sa)
		var mu := MU * grip * float(w.get("surf", 1.0)) * float(w.get("dmg_grip", 1.0)) * clampf(1.0 - 0.000045 * (fs - 4200.0), 0.75, 1.15)
		var fmag := mu * fs * _tire_curve(sl)
		var fx := 0.0
		var fy := 0.0
		if sl > 0.0001:
			fx = fmag * sk / sl * MU_LONG
			fy = -fmag * sa / sl * 0.96
		# ABS/EBD: Bremsmoment je Rad auf das begrenzen, was der Reifen knapp unter dem Haftungsgipfel überträgt
		# (in der Kurve bleibt Seitenführung reserviert, hinten etwas mehr -> stabiles Bremsen in der Kurve)
		if abs_on and t_brk > 0.0 and not (in_handbrake and rear) and absf(vf) > 2.0:
			var lat_use := minf(absf(sa), 1.0)
			var cap := mu * MU_LONG * fs * maxf(sqrt(1.0 - lat_use * lat_use), 0.45) * WHEEL_R * (0.88 if rear else 0.97)
			if t_brk > cap:
				t_brk = cap
				abs_active = true
		var m4 := mass * 0.25
		# Ausrollen ohne Eingabe: unter Schritttempo sanft bis zum Stillstand bremsen (~2,5 m/s², kein Anhalteruck);
		# darunter übernimmt die Haltefeder (siehe unten)
		var idle := spd_abs < 0.9 and throttle < 0.03 and in_brake < 0.03
		if idle and spd_abs > 0.12:
			t_brk = maxf(t_brk, m4 * 2.5 * WHEEL_R)
		# --- Längsdynamik Rad <-> Aufbau, implizit ---------------------------------------------------------
		# Zustand ist die Schlupfgeschwindigkeit s = ω·R − v. Reifenkraft linear um den Arbeitspunkt (Sekantensteifigkeit
		# k = Fx/s, damit auch im gesättigten Bereich richtig), dann ein impliziter Schritt für Rad UND Aufbauviertel:
		#   s_neu = (s + dt·M·R/J) / (1 + dt·k·(R²/J + 1/m))
		# Stabil bei jedem Tempo (vorher pendelten Kraft und Geschwindigkeit bei Schritttempo im 45-Hz-Takt), das
		# Gleichgewicht liegt exakt bei Reifenkraft × Radius = Antriebs-/Bremsmoment, die Radträgheit bleibt echt.
		var s_slip := om * WHEEL_R - vf
		var t_net := t_drive
		var locked := false
		if t_brk > 0.0:
			if absf(om) < 0.02 and absf(t_drive - fx * WHEEL_R) <= t_brk:
				locked = true                  # Rad steht und die Bremse hält es
			else:
				t_net -= signf(om) * t_brk
		var k_sec := mu * MU_LONG * fs * 3.86 / (KAPPA_PEAK * maxf(absf(vf), 2.5))
		if absf(s_slip) > 0.02:
			k_sec = absf(fx) / absf(s_slip)
		var g_inv := 1.0 / m4 + (0.0 if locked else WHEEL_R * WHEEL_R / iw)
		var s_new := (s_slip + (0.0 if locked else delta * t_net * WHEEL_R / iw)) / (1.0 + delta * k_sec * g_inv)
		fx = k_sec * s_new
		var om_new := 0.0
		if not locked:
			om_new = om + delta * (t_net - fx * WHEEL_R) / iw
			if t_brk > 0.0 and om_new * om < 0.0:
				om_new = 0.0                   # Bremse kehrt die Drehrichtung nicht um: Rad blockiert
		if in_handbrake and rear:
			om_new = 0.0
		# kein Überschwingen der Seitenkraft bei kleinen Geschwindigkeiten (Impulsgrenze)
		fy = clampf(fy, -m4 * absf(vs) / delta * 0.8, m4 * absf(vs) / delta * 0.8)
		# Haltekraft im Stand: Feder-Dämpfer um den Haltepunkt je Rad (steht auch am Hang und in Querneigung,
		# ohne zu kriechen); das Rad steht mit dem Wagen
		if idle and spd_abs <= 0.12:
			var lim := mu * fs * 0.9
			var hx: float = float(w.get("hold_x", 0.0)) + vf * delta
			var hy: float = float(w.get("hold_y", 0.0)) + vs * delta
			w["hold_x"] = hx
			w["hold_y"] = hy
			fx = clampf(-hx * m4 * HOLD_W * HOLD_W - vf * m4 * 2.0 * HOLD_W, -lim, lim)
			fy = clampf(-hy * m4 * HOLD_W * HOLD_W - vs * m4 * 2.0 * HOLD_W, -lim, lim)
			om_new = vf / WHEEL_R
		else:
			w["hold_x"] = 0.0
			w["hold_y"] = 0.0
		if rear:
			kappa_acc += maxf(kappa, absf(alpha) / ALPHA_PEAK * 0.12)
			kappa_n += 1
			if tc_on and kappa > 0.10 and t_drive > 50.0:
				tc_active = true
		w["omega"] = om_new
		w["kappa"] = kappa                 # für Reifenspuren/Qualm (SkidFX)
		if debug:
			_dbg[k] = "a=%.1f k=%.2f fz=%.0f fy=%.0f fx=%.0f" % [rad_to_deg(atan(alpha)), kappa, fs, fy, fx]
		var total := n * fs + f_dir * fx + s_dir * fy
		_fsum += total
		apply_force(total, pos - global_position)
		_wheel_roll[k] = _wheel_roll[k] + om_new * delta

	if debug:
		dbg = "FL[%s] FR[%s] RL[%s] RR[%s] esp=%s tc=%s" % [_dbg.get("FL", ""), _dbg.get("FR", ""), _dbg.get("RL", ""), _dbg.get("RR", ""), esp_active, tc_active]
	if debug:
		var a_meas := (linear_velocity - _prev_v) / delta
		dbg += " " + _dbg_contacts + " | a_meas=%.2f a_calc=%.2f fsumx=%.0f" % [a_meas.dot(fwd_body), (_fsum / mass + Vector3(0, -9.81, 0)).dot(fwd_body), _fsum.dot(fwd_body)]
		_prev_v = linear_velocity
	_fsum = Vector3.ZERO
	_kappa_rear = kappa_acc / maxf(kappa_n, 1)

	# Stabilitätskontrolle (leichter Eingriff gegen Schleudern)
	esp_active = false
	if esp_on and grounded >= 3 and spd_abs > 6.0 and not in_handbrake:
		# Soll-Gierrate: kinematisch, aber höchstens was die Reifen tragen (µ·g/v)
		var r_max := MU * grip * 9.81 * 0.9 / maxf(spd_abs, 1.0)
		var yaw_target := clampf(speed * tan(steer_angle) / WHEELBASE, -r_max, r_max)
		var yaw_err := angular_velocity.y - yaw_target
		var bx2 := global_transform.basis
		var beta := atan2(linear_velocity.dot(bx2.x), maxf(absf(speed), 1.0))
		# Übersteuern = Gierrate größer als Soll in Drehrichtung oder wachsender Schwimmwinkel
		var over := absf(angular_velocity.y) > absf(yaw_target) + 0.05 and signf(angular_velocity.y) == signf(yaw_target)
		# Eingriff erst ab ~8° Schwimmwinkel: das Heck darf spürbar kommen (GTA-artig), Dreher werden verhindert
		var thr := 0.14 if over else 0.28
		var b_lim := deg_to_rad(8.0)
		if absf(yaw_err) > thr or absf(beta) > b_lim:
			var corr := (maxf(absf(yaw_err) - thr, 0.0)) * signf(yaw_err)
			corr += -signf(beta) * maxf(absf(beta) - b_lim, 0.0) * 1.6 * signf(speed)
			apply_torque(Vector3.UP * (-corr * 4600.0 * clampf(spd_abs / 15.0, 0.0, 1.0)))
			esp_active = true

	slip = _slip_acc / maxf(grounded, 1)
	var vlat_b := linear_velocity.dot(global_transform.basis.x)
	_jit_sum += absf(vlat_b - _prev_vlat)
	_jit_n += 1
	_prev_vlat = vlat_b
	jitter = _jit_sum / maxf(_jit_n, 1)

	# Aufstellhilfe in der Luft / gekippt
	if grounded == 0:
		apply_torque(-angular_velocity * 800.0)
	_update_visuals(delta)

	# Festgefahren/auf dem Dach: automatisch zurücksetzen nach einer Weile
	if up_body.y < 0.2 and linear_velocity.length() < 1.5:
		_stuck_t += delta
		if _stuck_t > 3.0:
			reset_upright()
	else:
		_stuck_t = 0.0


func _update_visuals(delta: float) -> void:
	for k in wheels:
		var w: Dictionary = wheels[k]
		var node: Node3D = w["node"]
		var c: float = _comp[k]
		node.position = Vector3(w["local"].x, HUB_REST + clampf(c, -SUSP_DROOP, 0.14), w["local"].z)
		var st := steer_angle if w["steer"] else 0.0
		node.transform.basis = Basis(Vector3.UP, st) * Basis(Vector3.RIGHT, -_wheel_roll[k])
		if damage:
			damage.pose_wheel(k, node)       # Schaden: verbogene Aufhängung, platter Reifen
	# Leuchten
	var broken: float = damage.head_dmg if damage else 0.0
	var on := 1.0 if lights_on else 0.0
	# einzelne Leuchten schaltet der Schadensshader ab, „broken“ träfe alle zugleich
	CarModel.set_lights(_made, on, 1.0 if braking else 0.0, 0.0, 1.0 if speed < -0.4 else 0.0, 1.0, 0.0)
	for mi in _made["lights"]:
		(mi as MeshInstance3D).set_instance_shader_parameter("sign_on", (1.0 if _taxi_sign else 0.0) * lerpf(0.35, 0.55, on))
	for sl in _headlights:
		sl.visible = lights_on and broken < 0.98         # tagsüber keine Schattenkarte rechnen
		sl.light_energy = HEAD_ENERGY * (0.5 * (damage.lamp_light(8) + damage.lamp_light(9)) if damage else 1.0)
		# fällt eine Seite aus, rückt der gemeinsame Kegel zur anderen
		if damage:
			sl.position.x = 0.62 * (smoothstep(0.5, 0.6, float(damage.lamp[8])) - smoothstep(0.5, 0.6, float(damage.lamp[9])))


func reset_upright() -> void:
	var now := Time.get_ticks_msec() / 1000.0
	if now - _last_reset_t < 1.6:
		repair()
	_last_reset_t = now
	var p := global_position + Vector3(0, 1.2, 0)
	var yaw := global_transform.basis.get_euler().y
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO
	global_transform = Transform3D(Basis(Vector3.UP, yaw), p)
	_stuck_t = 0.0


func get_speed_kmh() -> float:
	return linear_velocity.length() * 3.6
