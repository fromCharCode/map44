extends SceneTree
## Sitzt die Beule am geknickten Gelenkbus an der getroffenen Stelle (Entwickler, ohne Bild)? Derselbe Punkt am Nachläufer
## wird bei gestrecktem und bei geknicktem Zug getroffen. Das Verschiebungsgitter rechnet in gestreckter Lage, Ort und Tiefe
## müssen deshalb bei jedem Knick gleich sein.
##   godot --headless --fixed-fps 60 --path . -s res://scripts/dev/bent_bus.gd [-- --alt=1 | --tempo=30]
## --alt=1 nimmt die Umrechnung heraus, so verhielt sich der Stand davor. --tempo ist das Tempo des Pkw (km/h).

const YAW := [0.0, 0.7, -0.7]
const BEHIND := 3.0               # Trefferpunkt hinter dem Gelenk (m)
const HALF := 1.27


class Ground extends Node3D:
	func height_at(_x: float, _z: float) -> float:
		return 0.0


var traffic: Traffic
var rows: Array = []
var n := 0
var kmh := 52.0


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--tempo="):
			kmh = float(a.substr(8))
	if "--alt=1" in OS.get_cmdline_user_args():
		var s: GDScript = load("res://scripts/car_damage.gd")
		s.source_code = s.source_code.replace("	if _tail == null:", "	if true:").replace("or up.name == &\"Bellows\"", "and false").replace("== &\"Rear\"", "== &\"-\"")
		s.reload()
	process_frame.connect(_frame)


func _frame() -> void:
	n += 1
	if n == 2:
		_setup()
	elif n == 10:
		for bus: BusCar in rows:
			var x := bus.rear.global_transform
			var side := x.basis.x
			# Tempoänderung des Busses durch einen Pkw mit 1,5 t, wie in bus_hold.gd
			bus.player_impact(-side * 1.15 * kmh / 3.6 * 1500.0 / (1500.0 + bus.mass_kg()), 0.0, x * Vector3(HALF, 0.8, BEHIND), side)
	elif n == 90:
		_report()


func _setup() -> void:
	var ground := Ground.new()
	root.add_child(ground)
	traffic = Traffic.new()
	traffic.enabled = false
	root.add_child(traffic)
	traffic.terrain = ground
	traffic.player = ground
	traffic.ignore_player = true
	for i in YAW.size():
		var x := 60.0 * i
		traffic.add_graph({"nodes": [{"id": 0, "pos": [x, 0.0, 0.0]}, {"id": 1, "pos": [x, 0.0, -3000.0]}],
			"edges": [{"a": 0, "b": 1, "oneway": 0, "len": 3000.0, "cls": "secondary", "speed": 50.0, "width": 7.0, "lanes": 2,
			"pts": [[x, 0.0, 0.0], [x, -1500.0, 0.0], [x, -3000.0, 0.0]]}]})
		var bus := BusCar.new()
		traffic.add_child(bus)
		bus.is_bus = true
		bus.setup(traffic, "bus_articulated.glb", Color(0.79, 0.575, 0.07), i, 1, 40.0)
		bus.set_physics_process(false)                   # sonst zieht das Fahrwerk den Zug wieder gerade
		if bus.rear == null:
			bus.rear = bus.model_root.find_child("Rear", true, false) as Node3D
		bus.rear.transform.basis = Basis(Vector3.UP, YAW[i])
		rows.append(bus)


func _report() -> void:
	var bad := 0
	var first := 0.0
	for i in rows.size():
		var bus: BusCar = rows[i]
		var d := bus.damage
		if d == null or d.field.tex == null:
			print("KNICK %.0f km/h, %.1f rad: keine Verformung" % [kmh, YAW[i]])
			bad += 1
			continue
		var at := bus.rear.position + Vector3(HALF, 0.8, BEHIND)
		# tiefste Stelle der Seitenwand
		var best := 0.0
		var z := 0.0
		for k in 1600:
			var p := Vector3(HALF, 0.3 + 0.15 * (k / 160), d.field.lo.z + d.field.size.z * (k % 160) / 159.0)
			var l := d.field.at(p).length()
			if l > best:
				best = l
				z = p.z
		if i == 0:
			first = best
		var ok := best > 0.005 and absf(z - at.z) < 0.9 and absf(best - first) < 0.15 * first and d.field.size.x < 3.6
		bad += int(not ok)
		print("KNICK %.0f km/h, %.1f rad: Beule %.0f mm (gerechnet %.0f mm) bei z %.2f m, getroffen bei %.2f m, Gitter %.2f m breit, %s" % [
			kmh, YAW[i], best * 1000.0, d.last_depth * 1000.0, z, at.z, d.field.size.x, "gut" if ok else "FALSCH"])
	print("URTEIL Knick: %d von %d Lagen falsch" % [bad, YAW.size()])
	quit(1 if bad > 0 else 0)
