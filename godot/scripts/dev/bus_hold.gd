extends SceneTree
## Bus nach einem Treffer (Entwickler, ohne Bild): Linienbusse fahren auf einer geraden Straße ohne Kreuzung und werden nach
## 6 s angestoßen. Gemessen wird, wie lange und wie weit sie danach stehen, ob der Warnblinker läuft und wann es weitergeht.
##   godot --headless --fixed-fps 90 --path . -s res://scripts/dev/bus_hold.gd
## Tempo: Pkw mit 1,5 t gegen den Bus, daraus folgt die Geschwindigkeitsänderung des Busses wie in player_car.gd.

const HIT := 6.0
const TOTAL := 100.0
# Name, Modell, Tempo des Pkw (km/h, mehrere Treffer nacheinander im Abstand von 1 s), bleibt liegen?
const CASES := [
	["Rempler 5", "bus_solo.glb", [5.0], false],
	["Stoß 20", "bus_solo.glb", [20.0], false],
	["Aufprall 50", "bus_solo.glb", [50.0], true],
	["Gelenkbus 50", "bus_articulated.glb", [50.0], true],
	["viermal 20", "bus_solo.glb", [20.0, 20.0, 20.0, 20.0], true],
]


class Ground extends Node3D:
	func height_at(_x: float, _z: float) -> float:
		return 0.0


var traffic: Traffic
var rows: Array = []
var steps := 0
var bad := 0


func _initialize() -> void:
	physics_frame.connect(_step)


func _setup() -> void:
	var ground := Ground.new()
	root.add_child(ground)
	var player := Node3D.new()
	root.add_child(player)
	traffic = Traffic.new()
	traffic.enabled = false                  # keine weiteren Fahrzeuge, keines wird entfernt
	root.add_child(traffic)
	traffic.terrain = ground
	traffic.player = player
	traffic.ignore_player = true
	for i in CASES.size():
		var x := 60.0 * i
		traffic.add_graph({"nodes": [{"id": 0, "pos": [x, 0.0, 0.0]}, {"id": 1, "pos": [x, 0.0, -3000.0]}],
			"edges": [{"a": 0, "b": 1, "oneway": 0, "len": 3000.0, "cls": "secondary", "speed": 50.0, "width": 7.0, "lanes": 2,
			"pts": [[x, 0.0, 0.0], [x, -1500.0, 0.0], [x, -3000.0, 0.0]]}]})
		var bus := BusCar.new()
		traffic.add_child(bus)
		bus.is_bus = true
		bus.setup(traffic, CASES[i][1], Color(0.79, 0.575, 0.07), i, 1, 40.0)
		rows.append({"bus": bus, "hits": 0, "at": Vector3.ZERO, "way": 0.0, "go": -1.0, "blink": 0, "n": 0, "v0": 0.0})


func _step() -> void:
	steps += 1
	if steps == 2:
		_setup()
	if steps < 3:
		return
	var t := (steps - 3) / 90.0
	for i in rows.size():
		var r: Dictionary = rows[i]
		var bus: BusCar = r["bus"]
		var kmh: Array = CASES[i][2]
		var k: int = r["hits"]
		if k < kmh.size() and t >= HIT + k:
			if k == 0:
				r["v0"] = bus.speed
			var dv: float = 1.15 * float(kmh[k]) / 3.6 * 1500.0 / (1500.0 + bus.mass_kg())
			var side := bus.global_transform.basis.x
			bus.player_impact(-side * dv, 0.0, bus.global_position + side * 1.27 + Vector3(0, 0.6, 0), side)
			r["hits"] = k + 1
			r["at"] = bus.pos
			r["dv"] = dv
		elif k > 0 and float(r["go"]) < 0.0:
			r["way"] = maxf(r["way"], bus.pos.distance_to(r["at"]))
			if bus.hold_t > 0.0:
				r["n"] += 1
				r["blink"] += int(_hazard(bus))
			if bus.speed > 0.5:
				r["go"] = t - HIT
	if t >= TOTAL:
		for i in rows.size():
			_report(CASES[i], rows[i])
		print("URTEIL gesamt: %d von %d Fällen nicht bestanden" % [bad, CASES.size()])
		quit(1 if bad > 0 else 0)


## Warnblinker, wie er bei den Leuchten ankommt
func _hazard(bus: BusCar) -> bool:
	for li in bus.lights:
		if is_instance_valid(li) and li is MeshInstance3D:
			var mi := li as MeshInstance3D
			var l: Variant = mi.get_instance_shader_parameter("ind_l")
			var r: Variant = mi.get_instance_shader_parameter("ind_r")
			return l != null and r != null and float(l) > 0.5 and float(r) > 0.5
	return false


func _report(c: Array, r: Dictionary) -> void:
	var bus: BusCar = r["bus"]
	var stays: bool = float(r["go"]) < 0.0
	var blink := float(r["blink"]) / maxf(r["n"], 1)
	var ok: bool = stays == bool(c[3]) and float(r["v0"]) > 3.0 and blink > 0.95
	bad += int(not ok)
	print("BUS %-14s %s: vorher %.0f km/h, dv %.2f m/s, %s, liegengeblieben %s, Warnblinker in %.0f %% der Haltezeit" % [c[0],
		"bestanden" if ok else "NICHT bestanden", float(r["v0"]) * 3.6, r["dv"],
		"steht bis zum Ende (Weg %.2f m)" % r["way"] if stays else "fährt nach %.1f s weiter" % r["go"],
		str(bus.disabled), 100.0 * blink])
