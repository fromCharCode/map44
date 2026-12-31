extends SceneTree
## Fahrleistungen des Taxis auf ebener Fläche ohne Stadt: Beschleunigung, Höchsttempo, Bremsweg, Ruhe im Geradeauslauf und ein
## Fahrstreifenwechsel bei hohem Tempo.
##   godot --headless --path . --fixed-fps 90 --script res://scripts/dev/vmax_test.gd

var car: PlayerCar
var t := 0.0
var phase := 0
var marks := {}
var s0 := Vector3.ZERO
var t0 := 0.0
var top := 0.0
var top_t := 0.0
var wob := 0.0
var wob_n := 0
var yaw0 := 0.0
var peak := 0.0
var x0 := 0.0


func _initialize() -> void:
	var g := StaticBody3D.new()
	g.collision_layer = 1
	for i in 60:                                       # 12 km in Platten, eine einzige so große rechnet zu ungenau
		var cs := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = Vector3(300, 2, 200)
		cs.shape = b
		cs.position = Vector3(0, -1, -float(i) * 200.0 + 100.0)
		g.add_child(cs)
	root.add_child(g)
	car = PlayerCar.new()
	root.add_child(car)
	car.setup()
	car.position = Vector3(0, 0.6, 0)
	car.override_input = true
	car.steer_assist = 1.0
	physics_frame.connect(_step)


func _kmh() -> float:
	return absf(car.speed) * 3.6


func _next(p: int) -> void:
	phase = p
	t0 = t
	s0 = car.global_position
	wob = 0.0
	wob_n = 0
	peak = 0.0
	yaw0 = car.rotation.y
	x0 = car.global_position.x


func _step() -> void:
	var dt := 1.0 / float(Engine.physics_ticks_per_second)
	t += dt
	if t < 1.5:
		return
	var v := _kmh()
	match phase:
		0:
			_next(1)
		1:
			car.in_throttle = 1.0
			for k in [50, 80, 100, 130, 160, 180, 200, 220, 230]:
				if v >= k and not marks.has(k):
					marks[k] = t - t0
			wob += absf(car.angular_velocity.y)
			wob_n += 1
			peak = maxf(peak, absf(car.global_position.x - x0))
			if v > top + 0.15:
				top = v
				top_t = t
			if t - top_t > 8.0 or t - t0 > 150.0:
				print("BESCHLEUNIGUNG ", marks)
				print("Höhe %.2f " % car.global_position.y, "HÖCHSTTEMPO %.0f km/h nach %.0f s, Gang %d, %.0f U/min, Seitenversatz %.2f m auf %.0f m, Ø Gierrate %.5f rad/s" % [top, top_t - t0, car.gear, car.rpm, peak, s0.distance_to(car.global_position), wob / maxf(wob_n, 1)])
				_next(2)
		2, 4:
			# Fahrstreifenwechsel: kurz links, kurz gegenlenken, dann Hände weg
			var q := t - t0
			car.in_throttle = 0.5
			car.in_steer = 0.25 if q < 0.6 else (-0.25 if q < 1.2 else 0.0)
			peak = maxf(peak, absf(car.angular_velocity.y))
			if q > 3.0:
				wob += absf(car.angular_velocity.y)
				wob_n += 1
			if q > 5.0:
				print("LENKSTOSS bei %.0f km/h: größte Gierrate %.3f rad/s, Querversatz %.1f m, Restgieren %.5f rad/s, Kurs %.1f Grad, Schräglage %.1f Grad" % [v, peak, car.global_position.x - x0, wob / maxf(wob_n, 1), rad_to_deg(wrapf(car.rotation.y - yaw0, -PI, PI)), rad_to_deg(car.rotation.z)])
				car.in_steer = 0.0
				_next(phase + 1)
		3, 5:
			car.in_throttle = 0.0
			car.in_brake = 1.0
			if not marks.has("b%d" % phase):
				marks["b%d" % phase] = v
			if v < 1.0:
				print("BREMSWEG aus %.0f km/h: %.0f m in %.1f s, Seitenversatz %.2f m" % [marks["b%d" % phase], s0.distance_to(car.global_position), t - t0, absf(car.global_position.x - x0)])
				car.in_brake = 0.0
				if phase == 5:
					quit()
				_next(6)
		6:
			car.in_throttle = 1.0
			if v > 130.0:
				_next(4)
	if t > 400.0:
		print("ABBRUCH in Phase ", phase, " bei ", v)
		quit()
