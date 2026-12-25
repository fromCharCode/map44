extends SceneTree
## Fahrverhalten des Spielerwagens nach einem Stoß (Entwickler, ohne Bild).
##   godot --headless --fixed-fps 90 --path . -s res://scripts/dev/crash_motion.gd [-- --nur=streif,heck,schieb,serie,reifen,last,balken --stand=<Ordner>]
## BALKEN: überhitzter Wagen im Stand. Wie weit sinkt der Temperaturbalken (DamageGauge), wie oft ertönt der Warnton?
## --stand lädt car_damage.gd, player_car.gd, damage_wreck.gd und ai_car.gd aus einem Ordner statt aus dem Projekt: So läuft
## dieselbe Probe mit einem früheren Stand zum Vergleich (git show <Stand>:godot/scripts/car_damage.gd > <Ordner>/car_damage.gd)
## STREIF: mit 14° und 50 km/h an Pkw, Bus und Hauswand entlang, „frei“ ist dieselbe Fahrt ohne Hindernis zum Vergleich
## HECK: Auffahren mit halber Überdeckung. SCHIEB: 3 s an Wand und Gelenkbus entlang, dabei zur Wand gelenkt
## SERIE: Treffer mit 50 km/h auf immer neue Autos, bis der Motor steht oder ein Rad fehlt
## REIFEN: Bremsweg aus 50 km/h und Kurvengrenze bei 70 km/h, je ein Wagen mit und ohne Reibwert der Karosserie (CarDamage.GLIDE)
## LAST: Motorlast bei gleichmäßiger Fahrt mit 30, 50 und 100 km/h und bei Vollgas. Davon hängt ab, wie schnell ein Motor ohne Kühlmittel überhitzt

const GAP := 40.0
const V := 50.0 / 3.6
const START := 1.5
const LANES := ["frei", "streif_pkw", "streif_bus", "streif_wand", "heck", "schieb_wand", "schieb_bus", "serie_seite", "serie_heck", "serie_streif",
	"reifen_brems_mit", "reifen_brems_ohne", "reifen_kurve_mit", "reifen_kurve_ohne", "last_30", "last_50", "last_100", "last_voll", "balken"]          # Kurven nach rechts, dort steht nichts mehr
const SHIFT := [0.0, 0.4, -0.4, 0.2, -0.2, 0.3, -0.3]          # Versatz der Treffer einer Serie (m)
const MAX_HITS := 25
const EVERY := 2.4                # Abstand der Treffer einer Serie (s)


class Stage extends Node3D:
	var env_mgr: EnvManager


## Stellvertreter für das HUD, zeichnet nur den Temperaturbalken
class Board extends Control:
	var car: PlayerCar
	var drawn := 0
	var texts := 0

	func _process(_delta: float) -> void:
		queue_redraw()

	func _draw() -> void:
		drawn += 1
		DamageGauge.show(self, Vector2.ZERO, car)

	func _text(_s: String, _p: Vector2, _size: int, _c: Color, _center := false) -> void:
		texts += 1


class Ground extends Node3D:
	func height_at(_x: float, _z: float) -> float:
		return 0.0


var holder: Node3D
var floor_body: StaticBody3D
var traffic: Traffic
var rows: Array = []
var steps := 0
var only := PackedStringArray()
var tag_all := "neu"


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--nur="):
			only = a.substr(6).split(",")
		elif a.begins_with("--stand="):
			tag_all = "alt"
			for f in ["car_damage", "damage_wreck", "ai_car", "player_car"]:
				var s: GDScript = load("res://scripts/%s.gd" % f)
				s.source_code = FileAccess.get_file_as_string("%s/%s.gd" % [a.substr(8), f])
				if s.source_code.is_empty() or s.reload() != OK:
					print("ABGEBROCHEN: %s.gd aus %s lässt sich nicht laden" % [f, a.substr(8)])
					quit(1)
					return
	physics_frame.connect(_step)


func _setup() -> void:
	EnvManager.register_globals()
	var env := EnvManager.new()
	root.add_child(env)
	env.setup(ImageTexture.create_from_image(FastNoiseLite.new().get_seamless_image(64, 64)))
	env.time_scale = 0.0
	holder = Stage.new()
	holder.set("env_mgr", env)
	root.add_child(holder)
	floor_body = StaticBody3D.new()
	holder.add_child(floor_body)
	_shape(floor_body, Vector3(1200, 1, 600), Vector3(200, -0.5, 0))
	var ground := Ground.new()
	holder.add_child(ground)
	traffic = Traffic.new()
	traffic.enabled = false
	holder.add_child(traffic)
	traffic.terrain = ground
	traffic.player = ground
	traffic.ignore_player = true
	traffic.add_graph({"nodes": [{"id": 0, "pos": [0.0, 0.0, 550.0]}, {"id": 1, "pos": [0.0, 0.0, 250.0]}],
		"edges": [{"a": 0, "b": 1, "oneway": 0, "len": 300.0, "cls": "secondary", "speed": 50.0, "width": 7.0, "lanes": 2,
		"pts": [[0.0, 550.0, 0.0], [0.0, 400.0, 0.0], [0.0, 250.0, 0.0]]}]})
	for i in LANES.size():
		if not only.is_empty() and not only.has(String(LANES[i]).get_slice("_", 0)) and LANES[i] != "frei":
			continue
		_lane(LANES[i], i * GAP)


func _shape(b: Node3D, size: Vector3, p: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	cs.position = p
	b.add_child(cs)


func _ai(file: String, p: Vector3, heading: float) -> AICar:
	var big := file.begins_with("bus")
	var a: AICar = BusCar.new() if big else AICar.new()
	traffic.add_child(a)
	a.is_bus = big
	a.setup(traffic, file, Color(0.68, 0.1, 0.1), 0, 1, 120.0)
	a.set_physics_process(false)
	a.speed = 0.0
	a.heading = heading
	a.pos = p
	a.sync_to_physics = false
	a.global_transform = Transform3D(Basis(Vector3.UP, heading), p)
	return a


func _lane(kind: String, x: float) -> void:
	var r := {"kind": kind, "x": x, "b": null, "yaw0": 0.0, "z0": 7.0, "v": V, "tc": -1.0, "hits": 0, "log": [], "end": "",
		"turn_a": 0.0, "turn_b": 0.0, "max_a": 0.0, "max_b": 0.0, "last_a": 0.0, "last_b": 0.0, "lift": 0.0, "tilt": 1.0, "rate": 0.0, "marks": {}}
	rows.append(r)
	match kind:
		"streif_wand", "schieb_wand":
			var w := StaticBody3D.new()
			w.collision_layer = 1
			holder.add_child(w)
			# Wandfläche 2,1 m neben der Fahrspur beim Streifen, 10 cm neben dem Wagen beim Schieben
			_shape(w, Vector3(0.6, 4.0, 160.0), Vector3(x + 0.3 + (2.1 if kind == "streif_wand" else 1.01), 2.0, -60.0))
		"streif_bus":
			r["b"] = _ai("bus_solo.glb", Vector3(x + 3.4, 0, 4.0), 0.0)
			(r["b"] as AICar).pos.z -= (r["b"] as AICar).rear_ext
		"schieb_bus":
			r["b"] = _ai("bus_articulated.glb", Vector3(x, 0, 0), 0.0)
			var b: AICar = r["b"]
			b.pos = Vector3(x + 1.01 + b._box_size.x * 0.5, 0, 9.5 - b.rear_ext)
		"streif_pkw", "heck", "serie_seite", "serie_heck", "serie_streif":
			_target(r)
	if r["b"] != null:
		(r["b"] as AICar).global_position = (r["b"] as AICar).pos
	if kind.contains("streif") or kind == "frei":
		r["yaw0"] = deg_to_rad(-14.0)
	if kind.begins_with("schieb"):
		r["v"] = 20.0 / 3.6
	var p := PlayerCar.new()
	holder.add_child(p)
	p.setup()
	p.override_input = true
	if kind.ends_with("_ohne"):
		p.physics_material_override = null          # Vergleich mit dem Standardwert 1,0
	r["a"] = p
	_place(r)


func _target(r: Dictionary) -> void:
	var old := r["b"] as AICar
	if old != null:
		if old.wreck != null and is_instance_valid(old.wreck):
			old.wreck.queue_free()
		old.queue_free()
	var s: float = SHIFT[int(r["hits"]) % SHIFT.size()]
	var x: float = r["x"]
	var file := "kombi_nord.glb"
	match String(r["kind"]):
		"serie_seite":
			r["b"] = _ai(file, Vector3(x - 1.6 + s, 0, -1.0), PI * 0.5)
		"serie_streif", "streif_pkw":
			r["b"] = _ai(file, Vector3(x + 3.0, 0, 1.5 + s), 0.0)
		_:
			r["b"] = _ai(file, Vector3(x + 0.9 + s, 0, -2.5), 0.0)


func _place(r: Dictionary) -> void:
	var p: PlayerCar = r["a"]
	p.global_transform = Transform3D(Basis(Vector3.UP, r["yaw0"]), Vector3(r["x"], 0.05, r["z0"]))
	p.linear_velocity = Vector3.ZERO
	p.angular_velocity = Vector3.ZERO
	p.in_steer = 0.0
	p.in_throttle = 0.0
	p.in_brake = 0.0


func _launch(r: Dictionary) -> void:
	var p: PlayerCar = r["a"]
	p.linear_velocity = p.global_transform.basis * Vector3(0, 0, -float(r["v"]))
	for k in p.wheels:
		p.wheels[k]["omega"] = float(r["v"]) / PlayerCar.WHEEL_R
	p.gear = 2
	r["last_a"] = p.global_rotation.y


static func _wrap(a: float) -> float:
	return wrapf(a, -PI, PI)


func _step() -> void:
	steps += 1
	if steps == 2:
		_setup()
	if steps < 3:
		return
	var t := (steps - 3) / 90.0
	var open := false
	for r in rows:
		_follow(r, t)
		open = open or r["end"] == ""
	if not open:
		_report()
		quit()


func _follow(r: Dictionary, t: float) -> void:
	if r["end"] != "":
		return
	var kind: String = r["kind"]
	var p: PlayerCar = r["a"]
	if kind.begins_with("serie"):
		_series(r, t)
		return
	if kind.begins_with("reifen"):
		_grip(r, t)
		return
	if kind.begins_with("last"):
		_load(r, t)
		return
	if kind == "balken":
		_gauge(r, t)
		return
	if t < START:
		return
	if not r.has("go"):
		r["go"] = true
		_launch(r)
	var b := r["b"] as AICar
	var body: Node3D = null if b == null else (b.wreck if b.wreck != null else b)
	if r["tc"] < 0.0:
		for o in p.get_colliding_bodies():
			if o != floor_body:
				r["tc"] = t
		if kind == "frei" and t > START + 0.3:
			r["tc"] = t
		if body != null:
			r["last_b"] = body.global_rotation.y
		if kind.begins_with("schieb"):
			_push(p, r["v"])
		if t > START + 3.0:
			r["end"] = "kein Kontakt"
		return
	var u: float = t - r["tc"]
	r["turn_a"] += _wrap(p.global_rotation.y - r["last_a"])
	r["last_a"] = p.global_rotation.y
	r["max_a"] = maxf(r["max_a"], absf(r["turn_a"]))
	r["rate"] = maxf(r["rate"], absf(p.angular_velocity.y))
	r["lift"] = maxf(r["lift"], p.global_position.y)
	r["tilt"] = minf(r["tilt"], p.global_basis.y.y)
	if body != null:
		r["turn_b"] += _wrap(body.global_rotation.y - r["last_b"])
		r["last_b"] = body.global_rotation.y
		r["max_b"] = maxf(r["max_b"], absf(r["turn_b"]))
	for m in ([0.5, 1.5, 3.0] if not kind.begins_with("schieb") else [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]):
		if u >= m and not r["marks"].has(m):
			r["marks"][m] = {"v": p.linear_velocity.length() * 3.6, "yaw": rad_to_deg(r["turn_a"]), "w": rad_to_deg(p.angular_velocity.y),
				"dmg": p.damage.total, "side": maxf(p.damage.left, p.damage.right), "deep": _deepest(p.damage),
				"other": b.damage.total if b != null and b.damage != null else 0.0}
	if kind.begins_with("schieb"):
		_push(p, r["v"])
		if u >= 3.0:
			r["end"] = "gut"
	elif kind == "heck":
		if u >= 4.0:
			r["end"] = "gut"
	else:
		# ab 1,5 s nach dem Kontakt nach links lenken: Gehorcht der Wagen noch?
		p.in_steer = -0.4 if u >= 1.5 else 0.0
		p.in_throttle = 0.35 if u >= 1.5 else 0.0
		if u >= 3.0:
			r["end"] = "gut"


## Tempo halten und leicht zur Wand lenken
func _push(p: PlayerCar, v: float) -> void:
	p.in_steer = 0.2
	p.in_throttle = clampf((v - p.linear_velocity.length()) * 0.6 + 0.15, 0.0, 1.0)


## tiefste Stelle im ganzen Verschiebungsgitter (m)
static func _deepest(d: CarDamage) -> float:
	var best := 0.0
	if d == null or d.field.tex == null:
		return best
	var lo := d.field.lo
	var s := d.field.size
	for i in 9:
		for j in 6:
			for k in 24:
				best = maxf(best, d.field.at(lo + s * Vector3(i / 8.0, j / 5.0, k / 23.0)).length())
	return best


func _series(r: Dictionary, t: float) -> void:
	var p: PlayerCar = r["a"]
	var u := t - START - EVERY * int(r["hits"])
	if u < 0.0:
		return
	if not r.has("go"):
		r["go"] = true
		_launch(r)
	if u < EVERY - 0.4:
		return
	# Bilanz dieses Treffers, danach frisches Ziel und 0,4 s Ruhe
	r.erase("go")
	var d := p.damage
	var before: float = r["log"][-1][0] if not (r["log"] as Array).is_empty() else 0.0
	if d.total <= before:
		r["miss"] = int(r.get("miss", 0)) + 1          # Treffer ohne neuen Schaden, zur Kontrolle der Probe
	r["hits"] += 1
	var lost := PackedStringArray()
	for k in d.wheel_lost:
		if d.wheel_lost[k]:
			lost.append(k)
	r["log"].append([d.total, d.front, d.mech.health, _cook(d.mech.coolant, d.mech.temp, d.front)])
	if d.mech.dead or d.mech.fire > 0.0 or not lost.is_empty():
		r["end"] = "Brand" if d.mech.fire > 0.0 else ("Motor steht" if d.mech.dead else "Rad ab (%s)" % ",".join(lost))
	elif int(r["hits"]) >= MAX_HITS:
		r["end"] = "fährt noch"
	else:
		_target(r)
		_place(r)


## Vollbremsung oder volle Lenkung ohne Hindernis. Beides fährt mit ABS und ESP, also so wie im Spiel
func _grip(r: Dictionary, t: float) -> void:
	if t < START:
		return
	var p: PlayerCar = r["a"]
	var brakes := String(r["kind"]).contains("brems")
	if not r.has("go"):
		r["go"] = true
		r["v"] = V if brakes else 70.0 / 3.6
		_launch(r)
		return
	var u := t - START
	var v := Vector2(p.linear_velocity.x, p.linear_velocity.z).length()
	if brakes:
		p.in_brake = 1.0
		if v < 0.1:
			r["way"] = absf(p.global_position.z - float(r["z0"]))
			r["u"] = u
			r["end"] = "gut"
	else:
		p.in_steer = 1.0
		# geglättet über rund 0,25 s, sonst zählt der Schlag beim Einlenken
		r["acc"] = lerpf(r.get("acc", 0.0), v * absf(p.angular_velocity.y), 1.0 / 22.0)
		r["rate"] = maxf(r["rate"], r["acc"])
		if u >= 3.0:
			r["way"] = p.global_position.x - float(r["x"])
			r["v"] = v
			r["end"] = "gut"
	if u > 8.0 and r["end"] == "":
		r["end"] = "steht nach 8 s nicht"


## Motorlast wie in PlayerCar._engine_think, gemittelt über die letzten 2 s
func _load(r: Dictionary, t: float) -> void:
	if t < START:
		return
	var p: PlayerCar = r["a"]
	var full := String(r["kind"]) == "last_voll"
	var want := 30.0 / 3.6 if full else float(String(r["kind"]).get_slice("_", 1)) / 3.6
	if not r.has("go"):
		r["go"] = true
		r["v"] = want
		_launch(r)
		return
	p.in_throttle = 1.0 if full else clampf((want - p.linear_velocity.length()) * 0.8 + 0.12, 0.0, 1.0)
	var u := t - START
	if u >= 4.0:
		r["n"] = int(r.get("n", 0)) + 1
		r["sum"] = float(r.get("sum", 0.0)) + clampf(absf(p.in_throttle) * 0.7 + p.rpm / 9000.0, 0.0, 1.2)
	if u >= 6.0:
		r["v"] = p.linear_velocity.length()
		r["thr"] = p.in_throttle
		r["end"] = "gut"


## Zwei Treffer wie im Fall SERIE, dann ohne Kühlmittel und fast am Ausfall 12 s stehen, danach reparieren
func _gauge(r: Dictionary, t: float) -> void:
	if t < START:
		return
	var p: PlayerCar = r["a"]
	var m := p.damage.mech
	var u := t - START
	if not r.has("panel"):
		var c := Board.new()
		c.car = p
		root.add_child(c)
		r["panel"] = c
		p.damage.strike(Vector3(0.3, 0.6, -2.2), Vector3(0, 0, 1), 11.0, 725.0)
	elif u > 0.5 and not r.has("second"):
		r["second"] = true
		p.damage.strike(Vector3(-0.3, 0.6, -2.2), Vector3(0, 0, 1), 11.0, 725.0)
	elif u > 1.5 and not r.has("t0"):
		r["t0"] = u
		m.coolant = 0.0
		m.temp = 1.0
	if r.has("t0"):
		var k := int(u - float(r["t0"]))
		if k >= (r["log"] as Array).size():
			r["log"].append([DamageGauge.fill(m.temp), m.stage, m.beeps, m.dead])
		if k >= 12:
			r["front"] = p.damage.front
			r["texts"] = (r["panel"] as Board).texts
			p.repair()
			r["after"] = [m.coolant, m.beeps]
			r["end"] = "gut"


## Zeit bis zum Motorausfall (s) bei Motorlast 0,5, also Fahrt mit viel Beschleunigen. Dieselbe Rechnung wie DamageMech.step.
## Wer ruhig fährt, kommt weiter: Gleichmäßig 50 km/h sind nur Last 0,30 (Fall LAST), nach zwei Heckaufprallen hält der Motor dann durch
func _cook(coolant: float, temp: float, fr: float) -> float:
	var leak := clampf((fr - 0.26) / 0.5, 0.0, 1.0)
	if leak <= 0.0:
		return INF
	var t := 0.0
	while t < 3600.0 and temp < 1.05:
		t += 0.5
		coolant = maxf(coolant - leak * 0.5 / 50.0, 0.0)
		var cooling := (0.25 + 0.69 * 0.75) * coolant
		var goal := clampf(0.35 + 0.5 * 0.25 + (1.0 - coolant) * (0.35 + 0.5 * 0.5) - cooling * 0.1, 0.2, 1.3)
		temp = move_toward(temp, goal, 0.5 * (0.02 if goal > temp else 0.03))
		if temp >= goal and coolant <= 0.0 and goal < 1.05:
			return INF
	return t


func _report() -> void:
	for r in rows:
		var kind: String = r["kind"]
		var tag := "%-12s %s" % [kind, tag_all]
		var m: Dictionary = r["marks"]
		if kind.begins_with("serie"):
			var l := PackedStringArray()
			for e in r["log"]:
				l.append("%.2f/%.2f/%.0f%%/%s" % [e[0], e[1], e[2] * 100.0, "-" if e[3] == INF else "%.0f s" % e[3]])
			print("SERIE %s: %d Treffer (%d ohne neuen Schaden), %s | gesamt/Front/Leistung/Motor hält bei Last 0,5 noch: %s" % [tag, r["hits"], r.get("miss", 0), r["end"], "  ".join(l)])
		elif r["end"] != "gut":
			print("FALL %s: %s" % [tag, r["end"]])
		elif kind.contains("brems"):
			print("REIFEN %s: Bremsweg aus 50 km/h %.2f m in %.2f s" % [tag, r["way"], r["u"]])
		elif kind == "balken":
			var l := PackedStringArray()
			for e in r["log"]:
				l.append("%.0f%%/%d/%d%s" % [e[0] * 100.0, e[1], e[2], " aus" if e[3] else ""])
			print("BALKEN %s: Front %.2f, je Sekunde Länge/Stufe/Töne: %s | %d-mal gezeichnet, nach Reparatur Kühlmittel %.2f, Töne %d" % [
				tag, r["front"], "  ".join(l), r["texts"], r["after"][0], r["after"][1]])
		elif kind.begins_with("last"):
			print("LAST %s: %.3f bei %.0f km/h, Gas %.2f, %.0f/min" % [tag, r["sum"] / r["n"], r["v"] * 3.6, r["thr"], (r["a"] as PlayerCar).rpm])
		elif kind.contains("kurve"):
			print("REIFEN %s: größte Querbeschleunigung %.2f m/s², nach 3 s %.1f km/h und %.2f m quer" % [tag, r["rate"], r["v"] * 3.6, r["way"]])
		elif kind.begins_with("schieb"):
			var l := PackedStringArray()
			for k in m:
				l.append("%.1f s: %.0f km/h, gesamt %.3f, Seite %.3f, %.0f mm, Gegner %.3f" % [k, m[k]["v"], m[k]["dmg"], m[k]["side"], m[k]["deep"] * 1000.0, m[k]["other"]])
			print("SCHIEB %s: %s" % [tag, " | ".join(l)])
		else:
			print("%s %s: 0,5 s %.0f km/h, Gier %.0f°, %.0f°/s | 1,5 s %.0f km/h, Gier %.0f°, %.0f°/s | danach Lenken links %+.0f° | größte Drehung %.0f°, Gegner %.0f°, Drehrate %.0f°/s, Höhe %.2f m, Neigung %.0f°, gesamt %.2f, %.0f mm" % [
				"HECK" if kind == "heck" else "STREIF", tag, m[0.5]["v"], m[0.5]["yaw"], m[0.5]["w"], m[1.5]["v"], m[1.5]["yaw"], m[1.5]["w"], m[3.0]["yaw"] - m[1.5]["yaw"],
				rad_to_deg(r["max_a"]), rad_to_deg(r["max_b"]), rad_to_deg(r["rate"]), r["lift"], rad_to_deg(acos(clampf(r["tilt"], -1.0, 1.0))), m[3.0]["dmg"], m[3.0]["deep"] * 1000.0])
